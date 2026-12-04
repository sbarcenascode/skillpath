"""Fixtures shared by every test.

pytest passes a fixture to any test that names it as a parameter; no import
is needed in the test file.
"""

import pytest

from skillpath.domain.skills import Skill, SkillGraph, SkillId


@pytest.fixture
def graph() -> SkillGraph:
    """A small graph, three levels deep, deliberately not in name order.

    JavaScript (1)
      Node.js (2)
        Express.js (3)
      TypeScript (4)
    Docker (5)
    """
    return SkillGraph(
        [
            Skill(SkillId(1), "JavaScript"),
            Skill(SkillId(4), "TypeScript", parent_id=SkillId(1)),
            Skill(SkillId(2), "Node.js", parent_id=SkillId(1)),
            Skill(SkillId(3), "Express.js", parent_id=SkillId(2)),
            Skill(SkillId(5), "Docker"),
        ]
    )
