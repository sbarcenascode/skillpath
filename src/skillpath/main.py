"""Composition root: the one module that knows every layer.

It reads settings, builds the real adapters and hands them to the web app.
Nothing runs at import time; uvicorn calls `build_app` (see the Makefile):

    uvicorn skillpath.main:build_app --factory
"""

from fastapi import FastAPI

from skillpath.adapters.skills_json import load_skill_graph
from skillpath.config import Settings
from skillpath.web.app import create_app


def build_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or Settings.from_env()
    return create_app(skill_graph=load_skill_graph(settings.skills_file))
