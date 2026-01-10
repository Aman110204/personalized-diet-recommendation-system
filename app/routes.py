from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
import json
import uuid

from app.schemas import UserInput
from app.inference import predict_diet
from db.database import get_db
from db.models import User, HealthMetric, DietPlan
from rules.rule_engine import is_diet_failing

router = APIRouter()


# =========================================================
# 🥗 PREDICT DIET (ONE CALL = ONE DAY)
# =========================================================
@router.post("/predict")
def predict(user_input: UserInput, db: Session = Depends(get_db)):

    # =====================================================
    # 1️⃣ IDENTIFY OR CREATE USER (STABLE EXTERNAL ID)
    # =====================================================
    user = None
    if user_input.user_id:
        user = (
            db.query(User)
            .filter(User.external_id == user_input.user_id)
            .first()
        )

    # ---------------- EXISTING USER VALIDATION ----------------
    if user:
        if user.height_cm != user_input.height_cm:
            raise HTTPException(400, "Height cannot be changed once set")

        if user.gender != user_input.gender:
            raise HTTPException(400, "Gender cannot be changed")

        if user.age >= 18 and user_input.age != user.age:
            raise HTTPException(400, "Age cannot be modified after 18")

        if user.age < 18 and user_input.age < user.age:
            raise HTTPException(400, "Age cannot decrease")

    # ---------------- NEW USER ----------------
    else:
        external_id = user_input.user_id or str(uuid.uuid4())
        user = User(
            external_id=external_id,
            name=user_input.name,
            age=user_input.age,
            gender=user_input.gender,
            height_cm=user_input.height_cm,
            meal_preference=user_input.meal_preference
        )
        db.add(user)
        db.commit()
        db.refresh(user)

    # =====================================================
    # 2️⃣ PREDICT DIET
    # =====================================================
    diet_type, meal_plan = predict_diet(user_input)

    # =====================================================
    # 3️⃣ BMI + HEALTH METRICS
    # =====================================================
    bmi = user_input.weight_kg / ((user_input.height_cm / 100) ** 2)

    metric = HealthMetric(
        user_id=user.id,
        weight_kg=user_input.weight_kg,
        bmi=bmi,
        activity_level=user_input.activity_level
    )
    db.add(metric)
    db.commit()

    # =====================================================
    # 4️⃣ ARCHIVE PREVIOUS ACTIVE DIETS
    # =====================================================
    db.query(DietPlan).filter(
        DietPlan.user_id == user.id,
        DietPlan.status == "ACTIVE"
    ).update({"status": "ARCHIVED"})
    db.commit()

    # =====================================================
    # 5️⃣ STORE TODAY'S DIET
    # =====================================================
    diet_entry = DietPlan(
        user_id=user.id,
        diet_type=diet_type,
        meal_plan_json=json.dumps(meal_plan),
        status="ACTIVE"
    )

    db.add(diet_entry)
    db.commit()

    # =====================================================
    # 6️⃣ RESPONSE
    # =====================================================
    return {
        "user_id": user.external_id,
        "diet_type": diet_type,
        "meal_plan": meal_plan,
        "status": "ACTIVE"
    }


# =========================================================
# 📈 USER PROGRESS
# =========================================================
@router.get("/user/{user_id}/progress")
def get_user_progress(user_id: str, db: Session = Depends(get_db)):

    user = db.query(User).filter(User.external_id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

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
        "bmis": [round(m.bmi, 2) for m in metrics]
    }


# =========================================================
# 📅 PREVIOUS DIETS (HISTORY – SIMPLE LIST)
# =========================================================
@router.get("/user/{user_id}/diets")
def get_user_diets(user_id: str, db: Session = Depends(get_db)):

    user = db.query(User).filter(User.external_id == user_id).first()
    if not user:
        return []

    diets = (
        db.query(DietPlan)
        .filter(DietPlan.user_id == user.id)
        .order_by(DietPlan.date.desc())
        .all()
    )

    return [
        {
            "date": d.date.strftime("%Y-%m-%d"),
            "diet_type": d.diet_type,
            "status": d.status,
            "meal_plan": d.meal_plan()
        }
        for d in diets
    ]


# =========================================================
# 📜 DIET HISTORY (DETAILED – NEW ENDPOINT)
# =========================================================
@router.get("/user/{external_id}/diet-history")
def get_diet_history(external_id: str, db: Session = Depends(get_db)):

    user = db.query(User).filter(User.external_id == external_id).first()
    if not user:
        return {"diets": []}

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
                "status": d.status
            }
            for d in diets
        ]
    }
