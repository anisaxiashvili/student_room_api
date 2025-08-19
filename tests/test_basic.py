from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_list_students_ok():
    r = client.get("/students")
    assert r.status_code == 200
    body = r.json()
    assert "total" in body and "items" in body

def test_move_student_conflict_same_room():
    s = client.get("/students/0").json()
    r = client.patch(f"/students/0/move", json={"to_room": s["room"]})
    assert r.status_code == 409
