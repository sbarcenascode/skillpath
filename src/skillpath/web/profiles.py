"""Web pages for profiles and skill gaps.

Every form posts to a small handler that calls one use case and redirects back
to the page, so refreshing the browser never submits a form twice.
"""

from typing import Annotated

from fastapi import APIRouter, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse

from skillpath.application import profiles as use_cases
from skillpath.application.skill_catalog import list_skills
from skillpath.domain.goals import GoalId
from skillpath.domain.levels import Level
from skillpath.domain.profiles import ProfileId
from skillpath.domain.skills import SkillId
from skillpath.web.dependencies import GoalsDep, ProfilesDep, SkillGraphDep
from skillpath.web.templating import templates

router = APIRouter(default_response_class=HTMLResponse, include_in_schema=False)


def _show_profile(profile_id: str) -> RedirectResponse:
    return RedirectResponse(f"/profiles/{profile_id}", status_code=303)


@router.get("/")
def home(
    request: Request, profiles: ProfilesDep, goals: GoalsDep, graph: SkillGraphDep
) -> HTMLResponse:
    return templates.TemplateResponse(
        request,
        "home.html",
        {"profiles": profiles.list_all(), "goals": goals, "graph": graph},
    )


@router.post("/profiles")
def create_profile(
    profiles: ProfilesDep,
    goals: GoalsDep,
    nickname: Annotated[str, Form()],
    years_experience: Annotated[int, Form()],
    goal_id: Annotated[str, Form()],
) -> RedirectResponse:
    profile = use_cases.create_profile(
        profiles,
        goals,
        nickname=nickname,
        years_experience=years_experience,
        goal_id=GoalId(goal_id),
    )
    return _show_profile(profile.id)


@router.get("/profiles/{profile_id}")
def show_profile(
    request: Request,
    profile_id: str,
    profiles: ProfilesDep,
    goals: GoalsDep,
    graph: SkillGraphDep,
) -> HTMLResponse:
    overview = use_cases.describe_profile(profiles, goals, graph, ProfileId(profile_id))
    return templates.TemplateResponse(
        request,
        "profile.html",
        {
            "overview": overview,
            "goals": goals,
            "skills": list_skills(graph),
            "levels": list(Level),
        },
    )


@router.post("/profiles/{profile_id}/goal")
def change_goal(
    profile_id: str,
    profiles: ProfilesDep,
    goals: GoalsDep,
    goal_id: Annotated[str, Form()],
) -> RedirectResponse:
    use_cases.change_goal(profiles, goals, ProfileId(profile_id), GoalId(goal_id))
    return _show_profile(profile_id)


@router.post("/profiles/{profile_id}/skills")
def set_skill(
    profile_id: str,
    profiles: ProfilesDep,
    graph: SkillGraphDep,
    skill_id: Annotated[int, Form()],
    level: Annotated[Level, Form()],
) -> RedirectResponse:
    use_cases.set_skill(
        profiles, graph, ProfileId(profile_id), SkillId(skill_id), level
    )
    return _show_profile(profile_id)


@router.post("/profiles/{profile_id}/skills/{skill_id}/remove")
def remove_skill(
    profile_id: str, skill_id: int, profiles: ProfilesDep
) -> RedirectResponse:
    use_cases.remove_skill(profiles, ProfileId(profile_id), SkillId(skill_id))
    return _show_profile(profile_id)


@router.post("/profiles/{profile_id}/gaps")
def add_gap(
    profile_id: str,
    profiles: ProfilesDep,
    graph: SkillGraphDep,
    skill_id: Annotated[int, Form()],
    level: Annotated[Level, Form()],
) -> RedirectResponse:
    use_cases.add_requirement(
        profiles, graph, ProfileId(profile_id), SkillId(skill_id), level
    )
    return _show_profile(profile_id)


@router.post("/profiles/{profile_id}/gaps/{skill_id}/remove")
def remove_gap(
    profile_id: str, skill_id: int, profiles: ProfilesDep, graph: SkillGraphDep
) -> RedirectResponse:
    use_cases.remove_requirement(
        profiles, graph, ProfileId(profile_id), SkillId(skill_id)
    )
    return _show_profile(profile_id)
