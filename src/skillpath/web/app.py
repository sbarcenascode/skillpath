"""Builds the FastAPI application from collaborators that are already built.

This module knows about HTTP and nothing about where its collaborators come
from: `skillpath.main` passes the real ones, tests pass small stand-ins.
"""

from fastapi import FastAPI

from skillpath.domain.skills import SkillGraph
from skillpath.web import skills
from skillpath.web.errors import register_error_handlers


def create_app(*, skill_graph: SkillGraph) -> FastAPI:
    app = FastAPI(title="Skillpath", version="0.1.0")
    app.state.skill_graph = skill_graph
    register_error_handlers(app)
    app.include_router(skills.router)
    return app
