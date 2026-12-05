"""Turns errors into HTTP responses, in one place: JSON for the API, else a page.

Handlers and use cases raise domain errors and never mention status codes.
To expose a new error, add it to `_STATUS_BY_ERROR`; anything unlisted that
derives from `DomainError` is a 400.
"""

from fastapi import FastAPI, Request, status
from fastapi.exception_handlers import (
    http_exception_handler,
    request_validation_exception_handler,
)
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, Response
from starlette.exceptions import HTTPException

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


def _is_api(request: Request) -> bool:
    return request.url.path.startswith("/api/")


def _error_page(request: Request, message: str, status_code: int) -> Response:
    return templates.TemplateResponse(
        request, "error.html", {"message": message}, status_code=status_code
    )


def _handle_domain_error(request: Request, error: Exception) -> Response:
    assert isinstance(error, DomainError)  # registered for DomainError only
    status_code = _status_for(error)
    if _is_api(request):
        # Same body shape as FastAPI's own errors, so clients parse one format.
        return JSONResponse(status_code=status_code, content={"detail": str(error)})
    return _error_page(request, str(error), status_code)


async def _handle_invalid_request(request: Request, error: Exception) -> Response:
    assert isinstance(error, RequestValidationError)
    if _is_api(request):
        return await request_validation_exception_handler(request, error)
    return _error_page(
        request,
        "Some details were missing or not valid",
        status.HTTP_422_UNPROCESSABLE_CONTENT,
    )


async def _handle_http_error(request: Request, error: Exception) -> Response:
    assert isinstance(error, HTTPException)
    if _is_api(request):
        return await http_exception_handler(request, error)
    return _error_page(request, "There's no page at this address", error.status_code)


def register_error_handlers(app: FastAPI) -> None:
    app.add_exception_handler(DomainError, _handle_domain_error)
    app.add_exception_handler(RequestValidationError, _handle_invalid_request)
    app.add_exception_handler(HTTPException, _handle_http_error)
