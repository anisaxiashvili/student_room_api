from pydantic import BaseModel, Field
from typing import Optional

class RoomIn(BaseModel):
    id: int
    name: str = Field(min_length=1, max_length=200)

class RoomPatch(BaseModel):
    name: str = Field(min_length=1, max_length=200)

class RoomOut(BaseModel):
    id: int
    name: str
    students: Optional[list["StudentOut"]] = None

from app.schemas.student import StudentOut
