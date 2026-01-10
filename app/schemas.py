from pydantic import BaseModel
from typing import List, Optional

class UserInput(BaseModel):
    user_id: str
    name: str

    age: int
    height_cm: float
    weight_kg: float
    gender: int
    activity_level: int

    meal_preference: str
    diet_goal: str
    health_conditions: List[str] = []
