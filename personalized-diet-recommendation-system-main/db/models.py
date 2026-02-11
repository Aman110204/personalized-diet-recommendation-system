import json
from datetime import datetime

from sqlalchemy import Boolean, Column, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from db.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    external_id = Column(String, unique=True, index=True, nullable=False)

    name = Column(String, nullable=False)
    age = Column(Integer)
    gender = Column(Integer)
    height_cm = Column(Float)
    meal_preference = Column(String, default="veg")
    current_diet_goal = Column(String, default="auto")
    health_conditions_json = Column(Text, default="[]")

    created_at = Column(DateTime, default=datetime.utcnow)

    account = relationship("Account", back_populates="user", uselist=False)
    metrics = relationship("HealthMetric", back_populates="user", cascade="all, delete-orphan")
    diet_plans = relationship("DietPlan", back_populates="user", cascade="all, delete-orphan")
    preferences = relationship(
        "UserPreference", back_populates="user", uselist=False, cascade="all, delete-orphan"
    )
    change_requests = relationship(
        "DietChangeRequest", back_populates="user", cascade="all, delete-orphan"
    )

    def health_conditions(self):
        try:
            return json.loads(self.health_conditions_json or "[]")
        except (TypeError, json.JSONDecodeError):
            return []


class Account(Base):
    __tablename__ = "accounts"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=False)
    role = Column(String, default="user", nullable=False)  # user / doctor / admin
    is_active = Column(Boolean, default=True, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="account")


class UserPreference(Base):
    __tablename__ = "user_preferences"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    preferred_foods_json = Column(Text, default="[]")
    disliked_foods_json = Column(Text, default="[]")
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user = relationship("User", back_populates="preferences")

    def preferred_foods(self):
        return json.loads(self.preferred_foods_json or "[]")

    def disliked_foods(self):
        return json.loads(self.disliked_foods_json or "[]")


class HealthMetric(Base):
    __tablename__ = "health_metrics"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    weight_kg = Column(Float)
    bmi = Column(Float)
    activity_level = Column(Integer)
    recorded_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="metrics")


class DietPlan(Base):
    __tablename__ = "diet_plans"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    date = Column(DateTime, default=datetime.utcnow, index=True)
    diet_type = Column(String, nullable=False)
    meal_plan_json = Column(Text, nullable=False)
    status = Column(String, default="ACTIVE")
    change_reason = Column(Text, nullable=True)
    auto_generated = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="diet_plans")

    def meal_plan(self):
        return json.loads(self.meal_plan_json)


class DietChangeRequest(Base):
    __tablename__ = "diet_change_requests"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    requested_goal = Column(String, nullable=False)
    reason = Column(Text, nullable=False)
    status = Column(String, default="PENDING")  # PENDING / APPROVED / REJECTED
    reviewed_by_account_id = Column(Integer, ForeignKey("accounts.id"), nullable=True)
    reviewed_note = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    reviewed_at = Column(DateTime, nullable=True)

    user = relationship("User", back_populates="change_requests")
