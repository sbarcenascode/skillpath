"""The learning path page, and everything the developer can do on it."""

from typing import Annotated, Literal

from fastapi import APIRouter, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse

from skillpath.application import paths as use_cases
from skillpath.application.coaching import ask_coach
from skillpath.application.profiles import remove_requirement, set_daily_minutes
from skillpath.domain.profiles import ProfileId
from skillpath.domain.skills import SkillId
from skillpath.web.dependencies import (
    CoachDep,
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
    coach: Literal["unavailable"] | None = None,
) -> HTMLResponse:
    overview = use_cases.describe_path(
        profiles, goals, graph, prerequisites, ProfileId(profile_id)
    )
    return templates.TemplateResponse(
        request, "path.html", {"overview": overview, "coach_failed": coach is not None}
    )


@router.post("/profiles/{profile_id}/path/coach")
def adapt_path(
    profile_id: str,
    profiles: ProfilesDep,
    goals: GoalsDep,
    graph: SkillGraphDep,
    prerequisites: PrerequisitesDep,
    coach: CoachDep,
) -> RedirectResponse:
    advised = ask_coach(
        profiles, goals, graph, prerequisites, coach, ProfileId(profile_id)
    )
    # The result is saved, so reloading the page doesn't ask (and pay) again.
    outcome = "" if advised else "?coach=unavailable"
    return RedirectResponse(f"/profiles/{profile_id}/path{outcome}", status_code=303)


@router.post("/profiles/{profile_id}/path/minutes")
def plan_around_free_time(
    profile_id: str, profiles: ProfilesDep, minutes: Annotated[int, Form()]
) -> RedirectResponse:
    set_daily_minutes(profiles, ProfileId(profile_id), minutes)
    return RedirectResponse(f"/profiles/{profile_id}/path", status_code=303)


@router.post("/profiles/{profile_id}/path/{skill_id}/skip")
def skip_step(
    profile_id: str, skill_id: int, profiles: ProfilesDep, graph: SkillGraphDep
) -> RedirectResponse:
    remove_requirement(profiles, graph, ProfileId(profile_id), SkillId(skill_id))
    return RedirectResponse(f"/profiles/{profile_id}/path", status_code=303)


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
