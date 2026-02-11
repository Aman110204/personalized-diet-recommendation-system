from typing import List, Literal, Optional

from pydantic import BaseModel, EmailStr, Field, confloat, conint, constr, validator


class RegisterRequest(BaseModel):
    name: constr(strip_whitespace=True, min_length=2, max_length=80)
    email: EmailStr
    password: constr(min_length=8, max_length=128)
    role: Literal["user", "doctor", "admin"] = "user"
    signup_key: Optional[str] = None


class LoginRequest(BaseModel):
    email: EmailStr
    password: constr(min_length=8, max_length=128)


class UserInput(BaseModel):
    user_id: Optional[str] = None
    name: constr(strip_whitespace=True, min_length=2, max_length=80)

    age: conint(ge=13, le=100)
    height_cm: confloat(gt=100, lt=250)
    weight_kg: confloat(gt=20, lt=350)
    gender: Literal[0, 1]
    activity_level: Literal[0, 1, 2]

    meal_preference: Literal["veg", "non_veg", "eggetarian"]
    diet_goal: Literal["auto", "weight_loss", "maintenance", "weight_gain"]
    health_conditions: List[Literal["diabetes", "hypertension", "thyroid", "pcos"]] = Field(
        default_factory=list
    )
    preferred_foods: List[constr(strip_whitespace=True, min_length=2, max_length=60)] = Field(
        default_factory=list
    )
    disliked_foods: List[constr(strip_whitespace=True, min_length=2, max_length=60)] = Field(
        default_factory=list
    )

    @validator("health_conditions", "preferred_foods", "disliked_foods")
    def dedupe_lists(cls, values: List[str]) -> List[str]:
        return list(dict.fromkeys(values))


class UpdatePreferencesRequest(BaseModel):
    meal_preference: Optional[Literal["veg", "non_veg", "eggetarian"]] = None
    preferred_foods: List[constr(strip_whitespace=True, min_length=2, max_length=60)] = Field(
        default_factory=list
    )
    disliked_foods: List[constr(strip_whitespace=True, min_length=2, max_length=60)] = Field(
        default_factory=list
    )
    health_conditions: List[Literal["diabetes", "hypertension", "thyroid", "pcos"]] = Field(
        default_factory=list
    )


class DietChangeRequestCreate(BaseModel):
    requested_goal: Literal["weight_loss", "maintenance", "weight_gain"]
    reason: constr(strip_whitespace=True, min_length=15, max_length=600)


class DietChangeReviewRequest(BaseModel):
    approve: bool
    review_note: constr(strip_whitespace=True, min_length=4, max_length=240)
