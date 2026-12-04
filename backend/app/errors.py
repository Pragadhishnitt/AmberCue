import uuid

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse


class ApiException(Exception):
    def __init__(
        self,
        status_code: int,
        code: str,
        message: str,
        field_errors: list[dict[str, str]] | None = None,
        retryable: bool = False,
        current_version: int | None = None,
        current_evidence_revision: int | None = None,
    ) -> None:
        self.status_code = status_code
        self.code = code
        self.message = message
        self.field_errors = field_errors or []
        self.retryable = retryable
        self.current_version = current_version
        self.current_evidence_revision = current_evidence_revision


def _request_id(request: Request) -> str:
    return request.headers.get("X-Request-Id") or f"req-{uuid.uuid4().hex[:12]}"


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(ApiException)
    async def handle_api_exception(request: Request, exc: ApiException) -> JSONResponse:
        body: dict = {
            "code": exc.code,
            "message": exc.message,
            "field_errors": exc.field_errors,
            "retryable": exc.retryable,
            "request_id": _request_id(request),
        }
        if exc.current_version is not None:
            body["current_version"] = exc.current_version
        if exc.current_evidence_revision is not None:
            body["current_evidence_revision"] = exc.current_evidence_revision
        return JSONResponse(status_code=exc.status_code, content=body)

    @app.exception_handler(RequestValidationError)
    async def handle_validation_error(request: Request, exc: RequestValidationError) -> JSONResponse:
        field_errors = [
            {
                "path": ".".join(str(part) for part in err.get("loc", []) if part != "body"),
                "message": err.get("msg", "Invalid value"),
            }
            for err in exc.errors()
        ]
        return JSONResponse(
            status_code=422,
            content={
                "code": "invalid_input",
                "message": "Request validation failed.",
                "field_errors": field_errors,
                "retryable": False,
                "request_id": _request_id(request),
            },
        )
