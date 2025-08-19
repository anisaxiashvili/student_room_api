from __future__ import annotations
from typing import Callable, TypeVar, Any, Optional
from app.core.constants import DEFAULT_LIMIT, DEFAULT_OFFSET

T = TypeVar("T")
def paginate(items: list[T], limit: int = DEFAULT_LIMIT, offset: int = DEFAULT_OFFSET) -> dict[str, Any]:
    total = len(items)
    sliced = items[offset: offset + limit]
    return {"total": total, "items": sliced}

def apply_sort(items: list[T], keyfunc: Callable[[T], Any], reverse: bool = False) -> list[T]:
    return sorted(items, key=keyfunc, reverse=reverse)
