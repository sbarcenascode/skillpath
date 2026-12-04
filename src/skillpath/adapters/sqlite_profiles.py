"""Keeps profiles in a SQLite file.

This class satisfies the `ProfileRepository` Protocol by having its methods; it
doesn't inherit from it. mypy checks the match where `main` connects the two.
"""

import sqlite3
from collections.abc import Iterator
from contextlib import closing, contextmanager
from pathlib import Path

from skillpath.domain.goals import GoalId
from skillpath.domain.levels import Level
from skillpath.domain.profiles import Profile, ProfileId, ProfileNotFoundError
from skillpath.domain.skills import SkillId

_SCHEMA = """
CREATE TABLE IF NOT EXISTS profiles (
    id               TEXT PRIMARY KEY,
    nickname         TEXT NOT NULL,
    years_experience INTEGER NOT NULL,
    goal_id          TEXT NOT NULL
) STRICT;

CREATE TABLE IF NOT EXISTS profile_skills (
    profile_id TEXT NOT NULL REFERENCES profiles (id),
    skill_id   INTEGER NOT NULL,
    level      INTEGER NOT NULL,
    PRIMARY KEY (profile_id, skill_id)
) STRICT;

-- The developer's edits to their gaps. A NULL target means "I don't need this".
CREATE TABLE IF NOT EXISTS gap_adjustments (
    profile_id   TEXT NOT NULL REFERENCES profiles (id),
    skill_id     INTEGER NOT NULL,
    target_level INTEGER,
    PRIMARY KEY (profile_id, skill_id)
) STRICT;
"""


class SqliteProfiles:
    def __init__(self, path: Path) -> None:
        self._path = path
        with self._transaction() as db:
            db.executescript(_SCHEMA)

    def save(self, profile: Profile) -> None:
        with self._transaction() as db:
            db.execute(
                """
                INSERT INTO profiles (id, nickname, years_experience, goal_id)
                VALUES (?, ?, ?, ?)
                ON CONFLICT (id) DO UPDATE SET
                    nickname = excluded.nickname,
                    years_experience = excluded.years_experience,
                    goal_id = excluded.goal_id
                """,
                (
                    profile.id,
                    profile.nickname,
                    profile.years_experience,
                    profile.goal_id,
                ),
            )
            db.execute("DELETE FROM profile_skills WHERE profile_id = ?", (profile.id,))
            db.executemany(
                "INSERT INTO profile_skills VALUES (?, ?, ?)",
                [(profile.id, *entry) for entry in profile.skills.items()],
            )
            db.execute(
                "DELETE FROM gap_adjustments WHERE profile_id = ?", (profile.id,)
            )
            db.executemany(
                "INSERT INTO gap_adjustments VALUES (?, ?, ?)",
                [(profile.id, *entry) for entry in profile.adjustments.items()],
            )

    def get(self, profile_id: ProfileId) -> Profile:
        with self._transaction() as db:
            return self._load(db, profile_id)

    def list_all(self) -> tuple[Profile, ...]:
        with self._transaction() as db:
            rows = db.execute(
                "SELECT id FROM profiles ORDER BY nickname COLLATE NOCASE, id"
            ).fetchall()
            return tuple(self._load(db, ProfileId(id_)) for (id_,) in rows)

    @staticmethod
    def _load(db: sqlite3.Connection, profile_id: ProfileId) -> Profile:
        row = db.execute(
            "SELECT nickname, years_experience, goal_id FROM profiles WHERE id = ?",
            (profile_id,),
        ).fetchone()
        if row is None:
            raise ProfileNotFoundError(profile_id)
        nickname, years_experience, goal_id = row

        skills = db.execute(
            "SELECT skill_id, level FROM profile_skills WHERE profile_id = ?",
            (profile_id,),
        )
        adjustments = db.execute(
            "SELECT skill_id, target_level FROM gap_adjustments WHERE profile_id = ?",
            (profile_id,),
        )
        return Profile(
            id=profile_id,
            nickname=nickname,
            years_experience=years_experience,
            goal_id=GoalId(goal_id),
            skills={SkillId(id_): Level(level) for id_, level in skills},
            adjustments={
                SkillId(id_): None if target is None else Level(target)
                for id_, target in adjustments
            },
        )

    @contextmanager
    def _transaction(self) -> Iterator[sqlite3.Connection]:
        """Open a connection, commit on success, roll back on error, always close.

        One connection per operation, because FastAPI runs handlers on several
        threads and a SQLite connection belongs to the thread that opened it.
        """
        with closing(sqlite3.connect(self._path)) as db, db:
            yield db
