"""Composition root: the one module that knows every layer.

It reads settings, builds the real adapters and hands them to the web app.
Nothing runs at import time; uvicorn calls `build_app` (see the Makefile):

    uvicorn skillpath.main:build_app --factory
"""

from fastapi import FastAPI

from skillpath.adapters.claude_coach import ClaudeCoach
from skillpath.adapters.goals_json import load_goals
from skillpath.adapters.prerequisites_json import load_prerequisites
from skillpath.adapters.skills_json import load_skill_graph
from skillpath.adapters.sqlite_profiles import SqliteProfiles
from skillpath.config import Settings
from skillpath.web.app import create_app


def build_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or Settings.from_env()
    graph = load_skill_graph(settings.skills_file)
    return create_app(
        skill_graph=graph,
        goals=load_goals(settings.goals_file, graph),
        prerequisites=load_prerequisites(settings.prerequisites_file, graph),
        profiles=SqliteProfiles(settings.database_file),
        coach=ClaudeCoach(),
    )
