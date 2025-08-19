from typing import Final

DEFAULT_LIMIT: Final[int] = 20
MAX_LIMIT: Final[int] = 100
DEFAULT_OFFSET: Final[int] = 0

SEX_M: Final[str] = "M"
SEX_F: Final[str] = "F"
ALLOWED_SEX: Final[set[str]] = {SEX_M, SEX_F}

SORTABLE_STUDENT_FIELDS: Final[set[str]] = {"id", "name", "birthday"}
SORTABLE_ROOM_FIELDS: Final[set[str]] = {"id", "name"}
INCLUDE_STUDENT: Final[str] = "room"
INCLUDE_ROOM: Final[str] = "students"

ERROR_TRACE_ID_HEADER: Final[str] = "X-Trace-Id"
