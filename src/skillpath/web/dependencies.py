"""What route handlers can ask for.

`main` hands the app its collaborators once, at startup (`create_app`). A
handler declares the ones it needs as typed parameters and FastAPI supplies
them per request. Tests build the app with stand-ins the same way.
"""

from typing import Annotated

from fastapi import Depends, Request

from skillpath.domain.skills import SkillGraph


def get_skill_graph(request: Request) -> SkillGraph:
    graph: SkillGraph = request.app.state.skill_graph
    return graph


SkillGraphDep = Annotated[SkillGraph, Depends(get_skill_graph)]
