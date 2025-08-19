from __future__ import annotations
from fastapi import APIRouter, Depends, Query, HTTPException, Request, Response, status
from typing import Optional, Literal
from app.core.constants import SORTABLE_ROOM_FIELDS, INCLUDE_ROOM
from app.core.errors import ApiError
from app.schemas.room import RoomIn, RoomPatch, RoomOut
from app.schemas.student import StudentOut
from app.api.utils_query import paginate, apply_sort

router = APIRouter(prefix="/rooms", tags=["Rooms"])

def get_services(request: Request):
    return request.app.state.room_svc, request.app.state.student_svc

@router.get("")
def list_rooms(
    request: Request,
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    sort: Optional[str] = Query(None),
    search: Optional[str] = None,
    include: Optional[Literal["students"]] = Query(None)
):
    room_svc, student_svc = get_services(request)
    items = list(room_svc.list())

    if search:
        items = [r for r in items if search.lower() in r.name.lower()]

    if sort:
        field = sort.lstrip("-")
        if field not in SORTABLE_ROOM_FIELDS:
            raise HTTPException(status_code=400, detail=f"Invalid sort field: {field}")
        reverse = sort.startswith("-")
        keymap = {
            "id": lambda r: r.id,
            "name": lambda r: r.name.lower(),
        }
        items = apply_sort(items, keymap[field], reverse)

    data = paginate(items, limit, offset)
    out_items: list[RoomOut] = [RoomOut(**r.__dict__) for r in data["items"]]

    if include == INCLUDE_ROOM:
        students_by_room: dict[int, list[StudentOut]] = {}
        for s in student_svc.list():
            students_by_room.setdefault(s.room, []).append(StudentOut(**s.__dict__))
        for o in out_items:
            o.students = students_by_room.get(o.id, [])

    return {"total": data["total"], "items": out_items}

@router.post("", status_code=201)
def create_room(request: Request, payload: RoomIn):
    room_svc, _ = get_services(request)
    try:
        r = room_svc.create(room_id=payload.id, name=payload.name)
        return RoomOut(**r.__dict__)
    except ApiError as e:
        raise_http_error(e)

@router.get("/{room_id}")
def get_room(request: Request, room_id: int, include: Optional[Literal["students"]] = Query(None)):
    room_svc, student_svc = get_services(request)
    try:
        r = room_svc.get(room_id)
        out = RoomOut(**r.__dict__)
        if include == INCLUDE_ROOM:
            out.students = [StudentOut(**s.__dict__) for s in student_svc.list() if s.room == room_id]
        return out
    except ApiError as e:
        raise_http_error(e)

@router.patch("/{room_id}")
def update_room(request: Request, room_id: int, payload: RoomPatch):
    room_svc, _ = get_services(request)
    try:
        r = room_svc.update(room_id, name=payload.name)
        return RoomOut(**r.__dict__)
    except ApiError as e:
        raise_http_error(e)

@router.delete("/{room_id}", status_code=204)
def delete_room(request: Request, room_id: int):
    room_svc, _ = get_services(request)
    try:
        room_svc.delete(room_id)
        return Response(status_code=204)
    except ApiError as e:
        raise_http_error(e)

@router.get("/{room_id}/students")
def list_room_students(
    request: Request,
    room_id: int,
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    sort: Optional[str] = Query(None),
    search: Optional[str] = None,
    sex: Optional[Literal["M","F"]] = Query(None),
):
    room_svc, student_svc = get_services(request)
    try:
        _ = room_svc.get(room_id)
    except ApiError as e:
        raise_http_error(e)

    items = [s for s in student_svc.list() if s.room == room_id]
    if search:
        items = [s for s in items if search.lower() in s.name.lower()]
    if sex:
        items = [s for s in items if s.sex == sex]

    if sort:
        field = sort.lstrip("-")
        keymap = {
            "id": lambda s: s.id,
            "name": lambda s: s.name.lower(),
            "birthday": lambda s: s.birthday,
        }
        if field not in keymap:
            raise HTTPException(status_code=400, detail=f"Invalid sort field: {field}")
        items = sorted(items, key=keymap[field], reverse=sort.startswith("-"))

    data = paginate(items, limit, offset)
    return {"total": data["total"], "items": [StudentOut(**s.__dict__) for s in data["items"]]}

def raise_http_error(e):
    from uuid import uuid4
    status_map = {
        "NOT_FOUND": 404,
        "CONFLICT": 409,
        "BAD_REQUEST": 400,
    }
    trace_id = str(uuid4())
    detail = e.to_dict(trace_id=trace_id) if hasattr(e, "to_dict") else {"message": str(e), "trace_id": trace_id}
    raise HTTPException(status_code=status_map.get(getattr(e, "code", ""), 400), detail=detail)
