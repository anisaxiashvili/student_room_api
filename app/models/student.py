from dataclasses import dataclass
from datetime import datetime

@dataclass(slots=True)
class Student:
    id: int
    name: str
    sex: str
    room: int
    birthday: datetime
