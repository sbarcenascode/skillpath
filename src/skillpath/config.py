"""Runtime settings, read from environment variables once at startup.

Only `main` reads settings; every other module receives plain values. The Claude
API key isn't one of them: the `anthropic` package reads it from the environment.
"""

import os
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Self


@dataclass(frozen=True, slots=True)
class Settings:
    skills_file: Path = Path("skills.json")
    goals_file: Path = Path("goals.json")
    prerequisites_file: Path = Path("prerequisites.json")
    database_file: Path = Path("skillpath.db")

    @classmethod
    def from_env(cls, env: Mapping[str, str] = os.environ) -> Self:
        """Build settings from `SKILLPATH_*` variables; unset ones keep defaults."""
        defaults = cls()
        return cls(
            skills_file=Path(env.get("SKILLPATH_SKILLS_FILE", defaults.skills_file)),
            goals_file=Path(env.get("SKILLPATH_GOALS_FILE", defaults.goals_file)),
            prerequisites_file=Path(
                env.get("SKILLPATH_PREREQUISITES_FILE", defaults.prerequisites_file)
            ),
            database_file=Path(
                env.get("SKILLPATH_DATABASE_FILE", defaults.database_file)
            ),
        )
