"""Turns domain errors into HTTP responses, in one place.

Handlers and use cases raise domain errors and never mention status codes.
To expose a new error, add it to `_STATUS_BY_ERROR`; anything unlisted that
derives from `DomainError` is a 400.
"""

from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from skillpath.domain.errors import DomainError
from skillpath.domain.skills import SkillNotFoundError

_STATUS_BY_ERROR: dict[type[DomainError], int] = {
    SkillNotFoundError: status.HTTP_404_NOT_FOUND,
}


def _status_for(error: DomainError) -> int:
    for error_type, status_code in _STATUS_BY_ERROR.items():
        if isinstance(error, error_type):
            return status_code
    return status.HTTP_400_BAD_REQUEST


def _handle_domain_error(_request: Request, error: Exception) -> JSONResponse:
    assert isinstance(error, DomainError)  # registered for DomainError only
    # Same body shape as FastAPI's own errors, so clients parse one format.
    return JSONResponse(status_code=_status_for(error), content={"detail": str(error)})


def register_error_handlers(app: FastAPI) -> None:
    app.add_exception_handler(DomainError, _handle_domain_error)
