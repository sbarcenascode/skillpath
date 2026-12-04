"""What route handlers can ask for.

`main` hands the app its collaborators once, at startup (`create_app`). A
handler declares the ones it needs as typed parameters and FastAPI supplies
them per request. Tests build the app with stand-ins the same way.
"""

from typing import Annotated

from fastapi import Depends, Request

from skillpath.application.profiles import ProfileRepository
from skillpath.domain.goals import GoalCatalog
from skillpath.domain.prerequisites import Prerequisites
from skillpath.domain.skills import SkillGraph


def get_skill_graph(request: Request) -> SkillGraph:
    graph: SkillGraph = request.app.state.skill_graph
    return graph


def get_goals(request: Request) -> GoalCatalog:
    goals: GoalCatalog = request.app.state.goals
    return goals


def get_prerequisites(request: Request) -> Prerequisites:
    prerequisites: Prerequisites = request.app.state.prerequisites
    return prerequisites


def get_profiles(request: Request) -> ProfileRepository:
    profiles: ProfileRepository = request.app.state.profiles
    return profiles


SkillGraphDep = Annotated[SkillGraph, Depends(get_skill_graph)]
GoalsDep = Annotated[GoalCatalog, Depends(get_goals)]
PrerequisitesDep = Annotated[Prerequisites, Depends(get_prerequisites)]
ProfilesDep = Annotated[ProfileRepository, Depends(get_profiles)]
