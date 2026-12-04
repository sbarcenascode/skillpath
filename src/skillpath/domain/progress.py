"""Progress on a learning path: what is done, and how the path has changed."""

from dataclasses import dataclass

from skillpath.domain.levels import Level
from skillpath.domain.paths import LearningPath
from skillpath.domain.profiles import Profile
from skillpath.domain.skills import Skill, SkillGraph


@dataclass(frozen=True, slots=True)
class Progress:
    done: tuple[tuple[Skill, Level], ...]
    """Finished steps, with the level each one reached."""
    added: tuple[Skill, ...]
    """Steps that joined the path since the last one was finished."""
    removed: tuple[Skill, ...]
    """Steps that left the path since then."""


def track_progress(profile: Profile, path: LearningPath, graph: SkillGraph) -> Progress:
    done = tuple(
        (graph.get(skill_id), reached)
        for skill_id, reached in profile.finished.items()
        # Removing a finished skill from the profile reopens its step.
        if profile.skills.get(skill_id, 0) >= reached
    )
    if not profile.finished:
        return Progress(done, added=(), removed=())

    on_path = {step.gap.skill.id for step in path.steps}
    return Progress(
        done=done,
        added=tuple(
            step.gap.skill
            for step in path.steps
            if step.gap.skill.id not in profile.steps_left
        ),
        removed=tuple(
            skill
            for skill in graph
            if skill.id in profile.steps_left and skill.id not in on_path
        ),
    )
