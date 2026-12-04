from __future__ import annotations

from typing import Any


class CueError(Exception):
    """A domain failure returned to the caller as a text-encoded ApiError."""

    def __init__(self, code: str, message: str, *, retryable: bool = False, **extra: Any) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.retryable = retryable
        self.extra = {k: v for k, v in extra.items() if v is not None}

    def to_api_error(self, request_id: str) -> dict[str, Any]:
        return {
            "code": self.code,
            "message": self.message,
            "field_errors": self.extra.pop("field_errors", []),
            "retryable": self.retryable,
            "request_id": request_id,
            **self.extra,
        }


def not_found() -> CueError:
    # One generic message for unknown and out-of-scope objects, so a caller
    # cannot learn that another project exists.
    return CueError("not_found", "The requested object was not found in this project.")
