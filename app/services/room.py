from __future__ import annotations
from typing import Iterable
from app.core.errors import NotFound, Conflict
from app.models.room import Room
from app.repos.protocols import RoomRepo, StudentRepo

class RoomSvc:
    def __init__(self, rooms: RoomRepo, students: StudentRepo):
        self.rooms = rooms
        self.students = students

    def list(self) -> Iterable[Room]:
        return self.rooms.list()

    def get(self, room_id: int) -> Room:
        r = self.rooms.get(room_id)
        if not r:
            raise NotFound("Room", id=room_id)
        return r

    def create(self, room_id: int, name: str) -> Room:
        if self.rooms.get(room_id):
            raise Conflict("Room already exists", id=room_id)
        return self.rooms.add(Room(id=room_id, name=name))

    def update(self, room_id: int, name: str) -> Room:
        r = self.get(room_id)
        r.name = name
        return self.rooms.update(r)

    def delete(self, room_id: int) -> None:
        if any(s.room == room_id for s in self.students.list()):
            raise Conflict("Cannot delete room with students", id=room_id)
        self.rooms.delete(room_id)
