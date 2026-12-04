"""The learning path page."""

from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse

from skillpath.application.paths import describe_path
from skillpath.domain.profiles import ProfileId
from skillpath.web.dependencies import (
    GoalsDep,
    PrerequisitesDep,
    ProfilesDep,
    SkillGraphDep,
)
from skillpath.web.templating import templates

router = APIRouter(default_response_class=HTMLResponse, include_in_schema=False)


@router.get("/profiles/{profile_id}/path")
def show_path(
    request: Request,
    profile_id: str,
    profiles: ProfilesDep,
    goals: GoalsDep,
    graph: SkillGraphDep,
    prerequisites: PrerequisitesDep,
) -> HTMLResponse:
    overview = describe_path(
        profiles, goals, graph, prerequisites, ProfileId(profile_id)
    )
    return templates.TemplateResponse(request, "path.html", {"overview": overview})
