from pydantic import BaseModel, Field, field_validator
from datetime import datetime
from typing import Optional
from app.core.constants import ALLOWED_SEX

class StudentIn(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    sex: str
    room: int
    birthday: datetime

    @field_validator("sex")
    @classmethod
    def validate_sex(cls, v: str) -> str:
        if v not in ALLOWED_SEX:
            raise ValueError(f"sex must be one of {ALLOWED_SEX}")
        return v

class StudentPatch(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=200)
    sex: Optional[str] = None
    room: Optional[int] = None
    birthday: Optional[datetime] = None

    @field_validator("sex")
    @classmethod
    def validate_sex(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return v
        if v not in ALLOWED_SEX:
            raise ValueError(f"sex must be one of {ALLOWED_SEX}")
        return v

class StudentOut(BaseModel):
    id: int
    name: str
    sex: str
    room: int
    birthday: datetime
    room_obj: Optional["RoomOut"] = None

class MoveIn(BaseModel):
    to_room: int

from app.schemas.room import RoomOut
