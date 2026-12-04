"""The learning path page, where steps are marked as done."""

from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse, RedirectResponse

from skillpath.application import paths as use_cases
from skillpath.domain.profiles import ProfileId
from skillpath.domain.skills import SkillId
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
    overview = use_cases.describe_path(
        profiles, goals, graph, prerequisites, ProfileId(profile_id)
    )
    return templates.TemplateResponse(request, "path.html", {"overview": overview})


@router.post("/profiles/{profile_id}/path/{skill_id}/finish")
def finish_step(
    profile_id: str,
    skill_id: int,
    profiles: ProfilesDep,
    goals: GoalsDep,
    graph: SkillGraphDep,
    prerequisites: PrerequisitesDep,
) -> RedirectResponse:
    use_cases.finish_step(
        profiles,
        goals,
        graph,
        prerequisites,
        ProfileId(profile_id),
        SkillId(skill_id),
    )
    return RedirectResponse(f"/profiles/{profile_id}/path", status_code=303)
