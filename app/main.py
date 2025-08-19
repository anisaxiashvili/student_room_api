from fastapi import FastAPI
from app.api.routers.students import router as students_router
from app.api.routers.rooms import router as rooms_router
from app.repos.json_repos import JsonStudentRepo, JsonRoomRepo
from app.services.student import StudentSvc
from app.services.room import RoomSvc
import os

def create_app() -> FastAPI:
    app = FastAPI(title="Student-Room API", version="1.0.0")

    base_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    root_path = os.path.dirname(base_path)
    students_path = os.path.join(root_path, "students.json")
    rooms_path = os.path.join(root_path, "rooms.json")

    student_repo = JsonStudentRepo(students_path)
    room_repo = JsonRoomRepo(rooms_path)

    app.state.student_svc = StudentSvc(student_repo, room_repo)
    app.state.room_svc = RoomSvc(room_repo, student_repo)

    app.include_router(students_router)
    app.include_router(rooms_router)

    return app

app = create_app()
