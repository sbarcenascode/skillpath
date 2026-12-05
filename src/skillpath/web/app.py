"""Builds the FastAPI application from collaborators that are already built.

This module knows about HTTP and nothing about where its collaborators come
from: `skillpath.main` passes the real ones, tests pass small stand-ins.
"""

from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from skillpath.application.coaching import Coach
from skillpath.application.profiles import ProfileRepository
from skillpath.domain.goals import GoalCatalog
from skillpath.domain.prerequisites import Prerequisites
from skillpath.domain.skills import SkillGraph
from skillpath.web import paths, skills
from skillpath.web import profiles as profile_pages
from skillpath.web.errors import register_error_handlers


def create_app(
    *,
    skill_graph: SkillGraph,
    goals: GoalCatalog,
    prerequisites: Prerequisites,
    profiles: ProfileRepository,
    coach: Coach,
) -> FastAPI:
    app = FastAPI(title="Skillpath", version="0.1.0")
    app.state.skill_graph = skill_graph
    app.state.goals = goals
    app.state.prerequisites = prerequisites
    app.state.profiles = profiles
    app.state.coach = coach
    register_error_handlers(app)
    app.include_router(skills.router)
    app.include_router(profile_pages.router)
    app.include_router(paths.router)
    app.mount("/static", StaticFiles(directory=Path(__file__).parent / "static"))
    return app
