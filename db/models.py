from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    DateTime,
    ForeignKey,
    Text
)
from sqlalchemy.orm import relationship
from datetime import datetime
import json

from db.database import Base


# =====================================================
# 👤 USER
# =====================================================
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)

    # Stable external identifier (client-side UUID)
    external_id = Column(String, unique=True, index=True, nullable=False)

    name = Column(String, nullable=False)
    age = Column(Integer)
    gender = Column(Integer)
    height_cm = Column(Float)

    meal_preference = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    metrics = relationship(
        "HealthMetric",
        back_populates="user",
        cascade="all, delete-orphan"
    )

    diet_plans = relationship(
        "DietPlan",
        back_populates="user",
        cascade="all, delete-orphan"
    )


# =====================================================
# 📈 HEALTH METRICS
# =====================================================
class HealthMetric(Base):
    __tablename__ = "health_metrics"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    weight_kg = Column(Float)
    bmi = Column(Float)
    activity_level = Column(Integer)

    recorded_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="metrics")


# =====================================================
# 🥗 DAILY DIET PLAN (ONE ROW = ONE DAY)
# =====================================================
class DietPlan(Base):
    __tablename__ = "diet_plans"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    date = Column(DateTime, default=datetime.utcnow, index=True)

    diet_type = Column(String, nullable=False)

    # Full daily diet stored as JSON
    meal_plan_json = Column(Text, nullable=False)

    status = Column(String, default="ACTIVE")  # ACTIVE / ARCHIVED

    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="diet_plans")

    def meal_plan(self):
        return json.loads(self.meal_plan_json)
