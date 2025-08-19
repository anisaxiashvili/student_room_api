from __future__ import annotations
from typing import Iterable, Optional
from datetime import datetime
import json, os
from app.models.student import Student
from app.models.room import Room

class JsonStudentRepo:
    def __init__(self, path: str):
        self.path = path
        self._data: list[dict] = self._load()

    def _load(self) -> list[dict]:
        if not os.path.exists(self.path):
            return []
        with open(self.path, "r", encoding="utf-8") as f:
            return json.load(f)

    def _save(self) -> None:
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(self._data, f, indent=2, default=str)

    def list(self) -> Iterable[Student]:
        for row in self._data:
            yield Student(
                id=row["id"],
                name=row["name"],
                sex=row["sex"],
                room=row["room"],
                birthday=datetime.fromisoformat(row["birthday"]),
            )

    def get(self, student_id: int) -> Optional[Student]:
        for row in self._data:
            if row["id"] == student_id:
                return Student(
                    id=row["id"],
                    name=row["name"],
                    sex=row["sex"],
                    room=row["room"],
                    birthday=datetime.fromisoformat(row["birthday"]),
                )
        return None

    def _next_id(self) -> int:
        return (max((row["id"] for row in self._data), default=-1) + 1)

    def add(self, s: Student) -> Student:
        if s.id is None:
            s.id = self._next_id()
        row = {
            "id": s.id, "name": s.name, "sex": s.sex, "room": s.room,
            "birthday": s.birthday.isoformat()
        }
        self._data.append(row)
        self._save()
        return s

    def update(self, s: Student) -> Student:
        for i, row in enumerate(self._data):
            if row["id"] == s.id:
                self._data[i] = {
                    "id": s.id, "name": s.name, "sex": s.sex, "room": s.room,
                    "birthday": s.birthday.isoformat()
                }
                self._save()
                return s
        raise KeyError("Student not found")

    def delete(self, student_id: int) -> None:
        self._data = [r for r in self._data if r["id"] != student_id]
        self._save()

class JsonRoomRepo:
    def __init__(self, path: str):
        self.path = path
        self._data: list[dict] = self._load()

    def _load(self) -> list[dict]:
        if not os.path.exists(self.path):
            return []
        with open(self.path, "r", encoding="utf-8") as f:
            return json.load(f)

    def _save(self) -> None:
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(self._data, f, indent=2)

    def list(self) -> Iterable[Room]:
        for row in self._data:
            yield Room(id=row["id"], name=row["name"])

    def get(self, room_id: int) -> Optional[Room]:
        for row in self._data:
            if row["id"] == room_id:
                return Room(id=row["id"], name=row["name"])
        return None

    def add(self, r: Room) -> Room:
        self._data.append({"id": r.id, "name": r.name})
        self._save()
        return r

    def update(self, r: Room) -> Room:
        for i, row in enumerate(self._data):
            if row["id"] == r.id:
                self._data[i] = {"id": r.id, "name": r.name}
                self._save()
                return r
        raise KeyError("Room not found")

    def delete(self, room_id: int) -> None:
        self._data = [r for r in self._data if r["id"] != room_id]
        self._save()
