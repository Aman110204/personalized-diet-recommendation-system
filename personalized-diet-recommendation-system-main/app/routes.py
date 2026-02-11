import json
import uuid
from datetime import datetime
from types import SimpleNamespace

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.auth import (
    create_access_token,
    get_current_account,
    hash_password,
    require_roles,
    verify_password,
)
from app.config import settings
from app.inference import predict_diet
from app.scheduler import refresh_diets_job
from app.schemas import (
    DietChangeRequestCreate,
    DietChangeReviewRequest,
    LoginRequest,
    RegisterRequest,
    UpdatePreferencesRequest,
    UserInput,
)
from db.database import get_db
from db.models import Account, DietChangeRequest, DietPlan, HealthMetric, User, UserPreference

router = APIRouter()


def _find_user_by_external_id(db: Session, external_id: str) -> User:
    user = db.query(User).filter(User.external_id == external_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


def _ensure_owner_or_staff(account: Account, user: User):
    if account.role in {"doctor", "admin"}:
        return
    if not account.user_id or account.user_id != user.id:
        raise HTTPException(status_code=403, detail="Access denied")


def _upsert_preferences(db: Session, user: User, payload):
    prefs = user.preferences
    if prefs is None:
        prefs = UserPreference(
            user_id=user.id,
            preferred_foods_json=json.dumps(payload.preferred_foods),
            disliked_foods_json=json.dumps(payload.disliked_foods),
        )
        db.add(prefs)
    else:
        prefs.preferred_foods_json = json.dumps(payload.preferred_foods)
        prefs.disliked_foods_json = json.dumps(payload.disliked_foods)


def _generate_diet_for_user(
    db: Session,
    user: User,
    metric: HealthMetric,
    change_reason: str = None,
    auto_generated: bool = False,
):
    prefs = user.preferences
    inferred_input = SimpleNamespace(
        age=user.age,
        height_cm=user.height_cm,
        weight_kg=metric.weight_kg,
        gender=user.gender,
        activity_level=metric.activity_level,
        meal_preference=user.meal_preference,
        diet_goal=user.current_diet_goal,
        health_conditions=user.health_conditions(),
        preferred_foods=prefs.preferred_foods() if prefs else [],
        disliked_foods=prefs.disliked_foods() if prefs else [],
    )
    diet_type, meal_plan = predict_diet(inferred_input)
    db.query(DietPlan).filter(
        DietPlan.user_id == user.id, DietPlan.status == "ACTIVE"
    ).update({"status": "ARCHIVED"})
    entry = DietPlan(
        user_id=user.id,
        diet_type=diet_type,
        meal_plan_json=json.dumps(meal_plan),
        status="ACTIVE",
        change_reason=change_reason,
        auto_generated=auto_generated,
    )
    db.add(entry)
    return diet_type, meal_plan


@router.post("/auth/register")
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    if db.query(Account).filter(Account.email == payload.email).first():
        raise HTTPException(status_code=400, detail="Email already exists")

    if payload.role in {"admin", "doctor"} and payload.signup_key != settings.ADMIN_SIGNUP_KEY:
        raise HTTPException(status_code=403, detail="Invalid admin signup key")

    linked_user_id = None
    if payload.role == "user":
        user = User(external_id=str(uuid.uuid4()), name=payload.name)
        db.add(user)
        db.flush()
        linked_user_id = user.id

    account = Account(
        email=payload.email,
        password_hash=hash_password(payload.password),
        role=payload.role,
        user_id=linked_user_id,
    )
    db.add(account)
    db.commit()
    return {"message": "Registered successfully"}


@router.post("/auth/login")
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    account = db.query(Account).filter(Account.email == payload.email).first()
    if not account or not verify_password(payload.password, account.password_hash):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    token = create_access_token({"sub": account.email, "role": account.role})
    external_user_id = account.user.external_id if account.user else None
    return {
        "access_token": token,
        "token_type": "bearer",
        "role": account.role,
        "user_id": external_user_id,
    }


@router.get("/auth/me")
def me(account: Account = Depends(get_current_account)):
    return {
        "email": account.email,
        "role": account.role,
        "user_id": account.user.external_id if account.user else None,
    }


@router.post("/predict")
def predict(
    user_input: UserInput,
    db: Session = Depends(get_db),
    account: Account = Depends(require_roles("user", "doctor", "admin")),
):
    try:
        user = None
        if user_input.user_id:
            user = db.query(User).filter(User.external_id == user_input.user_id).first()

        if user is None and account.role == "user" and account.user_id:
            user = db.query(User).filter(User.id == account.user_id).first()

        if user:
            _ensure_owner_or_staff(account, user)
            if user.height_cm and user.height_cm != user_input.height_cm:
                raise HTTPException(400, "Height cannot be changed once set")
            if user.gender is not None and user.gender != user_input.gender:
                raise HTTPException(400, "Gender cannot be changed")
            if user.age and user.age >= 18 and user_input.age != user.age:
                raise HTTPException(400, "Age cannot be modified after 18")
            if user.age and user.age < 18 and user_input.age < user.age:
                raise HTTPException(400, "Age cannot decrease")
            user.name = user_input.name
        else:
            user = User(external_id=user_input.user_id or str(uuid.uuid4()), name=user_input.name)
            db.add(user)
            db.flush()
            if account.role == "user" and account.user_id is None:
                account.user_id = user.id

        user.age = user_input.age
        user.height_cm = user_input.height_cm
        user.gender = user_input.gender
        user.meal_preference = user_input.meal_preference
        user.current_diet_goal = user_input.diet_goal
        user.health_conditions_json = json.dumps(user_input.health_conditions)

        _upsert_preferences(db, user, user_input)

        diet_type, meal_plan = predict_diet(user_input)
        bmi = user_input.weight_kg / ((user_input.height_cm / 100) ** 2)
        metric = HealthMetric(
            user_id=user.id,
            weight_kg=user_input.weight_kg,
            bmi=bmi,
            activity_level=user_input.activity_level,
        )
        db.add(metric)

        db.query(DietPlan).filter(
            DietPlan.user_id == user.id, DietPlan.status == "ACTIVE"
        ).update({"status": "ARCHIVED"})
        db.add(
            DietPlan(
                user_id=user.id,
                diet_type=diet_type,
                meal_plan_json=json.dumps(meal_plan),
                status="ACTIVE",
                auto_generated=False,
            )
        )
        db.commit()

        return {
            "user_id": user.external_id,
            "diet_type": diet_type,
            "meal_plan": meal_plan,
            "status": "ACTIVE",
        }
    except HTTPException:
        db.rollback()
        raise
    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(status_code=500, detail="Database error")


@router.get("/user/{user_id}/progress")
def get_user_progress(
    user_id: str,
    db: Session = Depends(get_db),
    account: Account = Depends(require_roles("user", "doctor", "admin")),
):
    user = _find_user_by_external_id(db, user_id)
    _ensure_owner_or_staff(account, user)

    metrics = (
        db.query(HealthMetric)
        .filter(HealthMetric.user_id == user.id)
        .order_by(HealthMetric.recorded_at)
        .all()
    )
    if not metrics:
        return {"message": "No health data available"}
    return {
        "dates": [m.recorded_at.strftime("%Y-%m-%d") for m in metrics],
        "weights": [m.weight_kg for m in metrics],
        "bmis": [round(m.bmi, 2) for m in metrics],
    }


@router.get("/user/{external_id}/diet-history")
def get_diet_history(
    external_id: str,
    db: Session = Depends(get_db),
    account: Account = Depends(require_roles("user", "doctor", "admin")),
):
    user = _find_user_by_external_id(db, external_id)
    _ensure_owner_or_staff(account, user)

    diets = (
        db.query(DietPlan)
        .filter(DietPlan.user_id == user.id)
        .order_by(DietPlan.date.desc())
        .all()
    )
    return {
        "user": user.name,
        "diets": [
            {
                "date": d.date.strftime("%Y-%m-%d"),
                "diet_type": d.diet_type,
                "meal_plan": json.loads(d.meal_plan_json),
                "status": d.status,
                "change_reason": d.change_reason,
                "auto_generated": d.auto_generated,
            }
            for d in diets
        ],
    }


@router.put("/user/{external_id}/preferences")
def update_preferences(
    external_id: str,
    payload: UpdatePreferencesRequest,
    db: Session = Depends(get_db),
    account: Account = Depends(require_roles("user")),
):
    user = _find_user_by_external_id(db, external_id)
    _ensure_owner_or_staff(account, user)
    if payload.meal_preference:
        user.meal_preference = payload.meal_preference
    user.health_conditions_json = json.dumps(payload.health_conditions)
    _upsert_preferences(db, user, payload)
    db.commit()
    return {"message": "Preferences updated"}


@router.post("/user/{external_id}/change-diet")
def request_diet_change(
    external_id: str,
    payload: DietChangeRequestCreate,
    db: Session = Depends(get_db),
    account: Account = Depends(require_roles("user")),
):
    user = _find_user_by_external_id(db, external_id)
    _ensure_owner_or_staff(account, user)
    req = DietChangeRequest(
        user_id=user.id, requested_goal=payload.requested_goal, reason=payload.reason
    )
    db.add(req)
    db.commit()
    return {"message": "Diet change request submitted", "request_id": req.id}


@router.get("/doctor/change-requests")
def doctor_change_requests(
    db: Session = Depends(get_db), account: Account = Depends(require_roles("doctor", "admin"))
):
    rows = (
        db.query(DietChangeRequest, User)
        .join(User, DietChangeRequest.user_id == User.id)
        .order_by(DietChangeRequest.created_at.desc())
        .all()
    )
    return [
        {
            "id": req.id,
            "user_id": user.external_id,
            "user_name": user.name,
            "requested_goal": req.requested_goal,
            "reason": req.reason,
            "status": req.status,
            "created_at": req.created_at.isoformat(),
        }
        for req, user in rows
    ]


@router.post("/doctor/change-requests/{request_id}/review")
def review_change_request(
    request_id: int,
    payload: DietChangeReviewRequest,
    db: Session = Depends(get_db),
    account: Account = Depends(require_roles("doctor", "admin")),
):
    req = db.query(DietChangeRequest).filter(DietChangeRequest.id == request_id).first()
    if not req:
        raise HTTPException(status_code=404, detail="Request not found")
    if req.status != "PENDING":
        raise HTTPException(status_code=400, detail="Request already reviewed")

    req.status = "APPROVED" if payload.approve else "REJECTED"
    req.reviewed_note = payload.review_note
    req.reviewed_by_account_id = account.id
    req.reviewed_at = datetime.utcnow()

    if payload.approve:
        user = db.query(User).filter(User.id == req.user_id).first()
        user.current_diet_goal = req.requested_goal
        latest_metric = (
            db.query(HealthMetric)
            .filter(HealthMetric.user_id == user.id)
            .order_by(HealthMetric.recorded_at.desc())
            .first()
        )
        if latest_metric:
            _generate_diet_for_user(
                db, user, latest_metric, change_reason=req.reason, auto_generated=False
            )

    db.commit()
    return {"message": f"Request {req.status.lower()}"}


@router.get("/admin/users")
def admin_users(
    db: Session = Depends(get_db), account: Account = Depends(require_roles("admin"))
):
    users = db.query(User).order_by(User.created_at.desc()).all()
    return [
        {
            "user_id": u.external_id,
            "name": u.name,
            "meal_preference": u.meal_preference,
            "current_diet_goal": u.current_diet_goal,
            "health_conditions": u.health_conditions(),
            "created_at": u.created_at.isoformat(),
        }
        for u in users
    ]


@router.get("/admin/overview")
def admin_overview(
    db: Session = Depends(get_db), account: Account = Depends(require_roles("admin"))
):
    return {
        "total_users": db.query(User).count(),
        "active_diets": db.query(DietPlan).filter(DietPlan.status == "ACTIVE").count(),
        "pending_change_requests": db.query(DietChangeRequest)
        .filter(DietChangeRequest.status == "PENDING")
        .count(),
        "doctors": db.query(Account).filter(Account.role == "doctor").count(),
    }


@router.post("/admin/run-auto-refresh")
def admin_run_auto_refresh(account: Account = Depends(require_roles("admin"))):
    refresh_diets_job()
    return {"message": "Auto refresh job executed"}
