from dataclasses import dataclass
from typing import Any, Optional

@dataclass(slots=True)
class ApiError(Exception):
    code: str
    message: str
    details: Optional[dict[str, Any]] = None

    def to_dict(self, trace_id: Optional[str] = None) -> dict[str, Any]:
        data = {"code": self.code, "message": self.message}
        if self.details:
            data["details"] = self.details
        if trace_id:
            data["trace_id"] = trace_id
        return data

class NotFound(ApiError):
    def __init__(self, entity: str, **details: Any):
        super().__init__("NOT_FOUND", f"{entity} not found", details or None)

class Conflict(ApiError):
    def __init__(self, message: str, **details: Any):
        super().__init__("CONFLICT", message, details or None)

class BadRequest(ApiError):
    def __init__(self, message: str, **details: Any):
        super().__init__("BAD_REQUEST", message, details or None)
