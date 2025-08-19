from __future__ import annotations
from fastapi import APIRouter, Depends, Query, HTTPException, Request, Response, status
from typing import Optional, Literal
from app.core.constants import SORTABLE_STUDENT_FIELDS, INCLUDE_STUDENT, ERROR_TRACE_ID_HEADER
from app.core.errors import ApiError
from app.schemas.student import StudentIn, StudentPatch, StudentOut, MoveIn
from app.schemas.room import RoomOut
from app.services.student import StudentSvc
from app.services.room import RoomSvc
from app.api.utils_query import paginate, apply_sort

router = APIRouter(prefix="/students", tags=["Students"])

def get_services(request: Request) -> tuple[StudentSvc, RoomSvc]:
    return request.app.state.student_svc, request.app.state.room_svc

@router.get("")
def list_students(
    request: Request,
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    sort: Optional[str] = Query(None),
    search: Optional[str] = None,
    sex: Optional[Literal["M","F"]] = Query(None),
    room_id: Optional[int] = Query(None),
    include: Optional[Literal["room"]] = Query(None)
):
    student_svc, room_svc = get_services(request)
    items = list(student_svc.list())

    if search:
        items = [s for s in items if search.lower() in s.name.lower()]
    if sex:
        items = [s for s in items if s.sex == sex]
    if room_id is not None:
        items = [s for s in items if s.room == room_id]

    if sort:
        field = sort.lstrip("-")
        if field not in SORTABLE_STUDENT_FIELDS:
            raise HTTPException(status_code=400, detail=f"Invalid sort field: {field}")
        reverse = sort.startswith("-")
        keymap = {
            "id": lambda s: s.id,
            "name": lambda s: s.name.lower(),
            "birthday": lambda s: s.birthday,
        }
        items = apply_sort(items, keymap[field], reverse)

    data = paginate(items, limit, offset)
    out_items: list[StudentOut] = [StudentOut(**s.__dict__) for s in data["items"]]
    if include == INCLUDE_STUDENT:
        rooms = {r.id: r for r in room_svc.list()}
        for o in out_items:
            r = rooms.get(o.room)
            if r:
                o.room_obj = RoomOut(id=r.id, name=r.name)
    return {"total": data["total"], "items": out_items}

@router.post("", status_code=201)
def create_student(request: Request, payload: StudentIn):
    student_svc, _ = get_services(request)
    try:
        s = student_svc.create(**payload.model_dump())
        return StudentOut(**s.__dict__)
    except ApiError as e:
        raise_http_error(e)

@router.get("/{student_id}")
def get_student(request: Request, student_id: int, include: Optional[Literal["room"]] = Query(None)):
    student_svc, room_svc = get_services(request)
    try:
        s = student_svc.get(student_id)
        out = StudentOut(**s.__dict__)
        if include == INCLUDE_STUDENT:
            r = room_svc.get(s.room)
            out.room_obj = RoomOut(id=r.id, name=r.name)
        return out
    except ApiError as e:
        raise_http_error(e)

@router.patch("/{student_id}")
def update_student(request: Request, student_id: int, payload: StudentPatch):
    student_svc, _ = get_services(request)
    try:
        s = student_svc.update(student_id, **{k:v for k,v in payload.model_dump().items() if v is not None})
        return StudentOut(**s.__dict__)
    except ApiError as e:
        raise_http_error(e)

@router.delete("/{student_id}", status_code=204)
def delete_student(request: Request, student_id: int):
    student_svc, _ = get_services(request)
    try:
        student_svc.delete(student_id)
        return Response(status_code=204)
    except ApiError as e:
        raise_http_error(e)

@router.patch("/{student_id}/move")
def move_student(request: Request, student_id: int, payload: MoveIn):
    student_svc, room_svc = get_services(request)
    try:
        s = student_svc.move(student_id, to_room=payload.to_room)
        out = StudentOut(**s.__dict__)
        return out
    except ApiError as e:
        raise_http_error(e)

def raise_http_error(e: ApiError):
    status_map = {
        "NOT_FOUND": status.HTTP_404_NOT_FOUND,
        "CONFLICT": status.HTTP_409_CONFLICT,
        "BAD_REQUEST": status.HTTP_400_BAD_REQUEST,
    }
    from uuid import uuid4
    trace_id = str(uuid4())
    raise HTTPException(status_code=status_map.get(e.code, 400), detail=e.to_dict(trace_id=trace_id))
