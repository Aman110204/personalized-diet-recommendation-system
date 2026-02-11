import json
from datetime import datetime, timedelta
from types import SimpleNamespace

from apscheduler.schedulers.background import BackgroundScheduler

from app.inference import predict_diet
from db.database import SessionLocal
from db.models import DietPlan, HealthMetric, User

scheduler = BackgroundScheduler()


def refresh_diets_job():
    db = SessionLocal()
    try:
        users = db.query(User).all()
        for user in users:
            latest_metric = (
                db.query(HealthMetric)
                .filter(HealthMetric.user_id == user.id)
                .order_by(HealthMetric.recorded_at.desc())
                .first()
            )
            if not latest_metric:
                continue

            # Skip users who have not logged metrics recently.
            if latest_metric.recorded_at < datetime.utcnow() - timedelta(days=14):
                continue

            latest_diet = (
                db.query(DietPlan)
                .filter(DietPlan.user_id == user.id)
                .order_by(DietPlan.date.desc())
                .first()
            )
            if latest_diet and latest_diet.date.date() == datetime.utcnow().date():
                continue

            prefs = user.preferences
            payload = SimpleNamespace(
                age=user.age,
                height_cm=user.height_cm,
                weight_kg=latest_metric.weight_kg,
                gender=user.gender,
                activity_level=latest_metric.activity_level,
                meal_preference=user.meal_preference,
                diet_goal=user.current_diet_goal,
                health_conditions=user.health_conditions(),
                preferred_foods=prefs.preferred_foods() if prefs else [],
                disliked_foods=prefs.disliked_foods() if prefs else [],
            )
            diet_type, meal_plan = predict_diet(payload)
            db.query(DietPlan).filter(
                DietPlan.user_id == user.id, DietPlan.status == "ACTIVE"
            ).update({"status": "ARCHIVED"})
            db.add(
                DietPlan(
                    user_id=user.id,
                    diet_type=diet_type,
                    meal_plan_json=json.dumps(meal_plan),
                    status="ACTIVE",
                    auto_generated=True,
                    change_reason="Scheduled daily refresh",
                )
            )
        db.commit()
    finally:
        db.close()


def start_scheduler():
    if scheduler.running:
        return
    scheduler.add_job(refresh_diets_job, "cron", hour=6, minute=0, id="refresh_diets")
    scheduler.start()


def stop_scheduler():
    if scheduler.running:
        scheduler.shutdown(wait=False)
