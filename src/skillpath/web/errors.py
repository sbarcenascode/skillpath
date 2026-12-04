"""Turns domain errors into HTTP responses, in one place.

Handlers and use cases raise domain errors and never mention status codes.
To expose a new error, add it to `_STATUS_BY_ERROR`; anything unlisted that
derives from `DomainError` is a 400.
"""

from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse, Response

from skillpath.domain.errors import DomainError
from skillpath.domain.goals import GoalNotFoundError
from skillpath.domain.paths import StepNotFoundError
from skillpath.domain.profiles import ProfileNotFoundError
from skillpath.domain.skills import SkillNotFoundError
from skillpath.web.templating import templates

_STATUS_BY_ERROR: dict[type[DomainError], int] = {
    SkillNotFoundError: status.HTTP_404_NOT_FOUND,
    GoalNotFoundError: status.HTTP_404_NOT_FOUND,
    ProfileNotFoundError: status.HTTP_404_NOT_FOUND,
    StepNotFoundError: status.HTTP_404_NOT_FOUND,
}


def _status_for(error: DomainError) -> int:
    for error_type, status_code in _STATUS_BY_ERROR.items():
        if isinstance(error, error_type):
            return status_code
    return status.HTTP_400_BAD_REQUEST


def _handle_domain_error(request: Request, error: Exception) -> Response:
    assert isinstance(error, DomainError)  # registered for DomainError only
    status_code = _status_for(error)
    if request.url.path.startswith("/api/"):
        # Same body shape as FastAPI's own errors, so clients parse one format.
        return JSONResponse(status_code=status_code, content={"detail": str(error)})
    return templates.TemplateResponse(
        request, "error.html", {"message": str(error)}, status_code=status_code
    )


def register_error_handlers(app: FastAPI) -> None:
    app.add_exception_handler(DomainError, _handle_domain_error)
