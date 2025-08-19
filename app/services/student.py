from __future__ import annotations
from typing import Iterable
from datetime import datetime
from app.core.errors import NotFound, Conflict, BadRequest
from app.core.constants import ALLOWED_SEX
from app.models.student import Student
from app.models.room import Room
from app.repos.protocols import StudentRepo, RoomRepo

class StudentSvc:
    def __init__(self, students: StudentRepo, rooms: RoomRepo):
        self.students = students
        self.rooms = rooms

    def list(self) -> Iterable[Student]:
        return self.students.list()

    def get(self, student_id: int) -> Student:
        s = self.students.get(student_id)
        if not s:
            raise NotFound("Student", id=student_id)
        return s

    def create(self, name: str, sex: str, room: int, birthday: datetime) -> Student:
        if sex not in ALLOWED_SEX:
            raise BadRequest("Invalid sex", allowed=list(ALLOWED_SEX))
        if not self.rooms.get(room):
            raise NotFound("Room", id=room)
        new = Student(id=self._next_id(), name=name, sex=sex, room=room, birthday=birthday)
        return self.students.add(new)

    def update(self, student_id: int, **fields) -> Student:
        s = self.get(student_id)
        if "sex" in fields and fields["sex"] and fields["sex"] not in ALLOWED_SEX:
            raise BadRequest("Invalid sex", allowed=list(ALLOWED_SEX))
        if "room" in fields and fields["room"] is not None:
            rid = fields["room"]
            if not self.rooms.get(rid):
                raise NotFound("Room", id=rid)
        s.name = fields.get("name", s.name) or s.name
        s.sex = fields.get("sex", s.sex) or s.sex
        s.room = fields.get("room", s.room) if fields.get("room") is not None else s.room
        s.birthday = fields.get("birthday", s.birthday) or s.birthday
        return self.students.update(s)

    def delete(self, student_id: int) -> None:
        _ = self.get(student_id) 
        self.students.delete(student_id)

    def move(self, student_id: int, to_room: int) -> Student:
        s = self.get(student_id)
        if s.room == to_room:
            raise Conflict("Student already in target room", student_id=student_id, room=to_room)
        if not self.rooms.get(to_room):
            raise NotFound("Room", id=to_room)
        s.room = to_room
        return self.students.update(s)

    def _next_id(self) -> int:
        current = [x.id for x in self.students.list()]
        return (max(current) + 1) if current else 0
