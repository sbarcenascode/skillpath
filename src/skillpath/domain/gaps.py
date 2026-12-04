"""Gap analysis: what a developer still has to learn for their goal."""

from dataclasses import dataclass

from skillpath.domain.goals import Goal
from skillpath.domain.levels import Level
from skillpath.domain.profiles import Profile
from skillpath.domain.skills import Skill, SkillGraph


@dataclass(frozen=True, slots=True)
class SkillGap:
    """A skill the developer lacks (`current` is None) or has at too low a level."""

    skill: Skill
    current: Level | None
    target: Level


@dataclass(frozen=True, slots=True)
class GapAnalysis:
    missing: tuple[SkillGap, ...]
    removed: tuple[SkillGap, ...]
    """Gaps of the goal that the developer chose to leave out."""


def analyse_gaps(profile: Profile, goal: Goal, graph: SkillGraph) -> GapAnalysis:
    """Compare the profile with its goal, applying the developer's adjustments."""
    added = {
        skill_id: target
        for skill_id, target in profile.adjustments.items()
        if target is not None
    }
    gaps = [
        SkillGap(graph.get(skill_id), profile.skills.get(skill_id), target)
        for skill_id, target in {**goal.requirements, **added}.items()
        if profile.skills.get(skill_id, 0) < target
    ]
    left_out = profile.adjustments.keys() - added.keys()
    return GapAnalysis(
        missing=tuple(gap for gap in gaps if gap.skill.id not in left_out),
        removed=tuple(gap for gap in gaps if gap.skill.id in left_out),
    )
