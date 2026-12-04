"""HTTP routes for the skill graph.

The shape every route module follows:
- response schemas live here, at the edge, so the JSON contract can change
  without touching the domain (and the other way round);
- a handler asks for its dependencies, calls one use case, maps the result;
- no try/except: domain errors become responses in `skillpath.web.errors`;
- handlers are plain `def` (FastAPI runs them on a worker thread), which stays
  correct when a later handler calls blocking code such as SQLite.
"""

from typing import Self

from fastapi import APIRouter
from pydantic import BaseModel

from skillpath.application import skill_catalog
from skillpath.domain.skills import Skill, SkillId
from skillpath.web.dependencies import SkillGraphDep

router = APIRouter(prefix="/api/skills", tags=["skills"])


class SkillResponse(BaseModel):
    id: int
    name: str
    parent_id: int | None

    @classmethod
    def from_domain(cls, skill: Skill) -> Self:
        return cls(id=skill.id, name=skill.name, parent_id=skill.parent_id)


class SkillDetailResponse(SkillResponse):
    ancestors: list[SkillResponse]
    children: list[SkillResponse]

    @classmethod
    def from_detail(cls, detail: skill_catalog.SkillDetail) -> Self:
        return cls(
            id=detail.skill.id,
            name=detail.skill.name,
            parent_id=detail.skill.parent_id,
            ancestors=[SkillResponse.from_domain(s) for s in detail.ancestors],
            children=[SkillResponse.from_domain(s) for s in detail.children],
        )


@router.get("")
def list_skills(graph: SkillGraphDep) -> list[SkillResponse]:
    """Every skill, ordered by name. `parent_id` is a grouping, not a prerequisite."""
    return [SkillResponse.from_domain(s) for s in skill_catalog.list_skills(graph)]


@router.get("/{skill_id}", responses={404: {"description": "Unknown skill id"}})
def get_skill(skill_id: int, graph: SkillGraphDep) -> SkillDetailResponse:
    """One skill with the groups it sits in (outermost first) and its children."""
    detail = skill_catalog.describe_skill(graph, SkillId(skill_id))
    return SkillDetailResponse.from_detail(detail)
