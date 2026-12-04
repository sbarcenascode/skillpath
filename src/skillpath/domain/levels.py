"""How well someone knows a skill."""

from enum import IntEnum


class Level(IntEnum):
    """Ordered, so levels can be compared: `Level.BEGINNER < Level.ADVANCED`."""

    BEGINNER = 1
    INTERMEDIATE = 2
    ADVANCED = 3

    @property
    def label(self) -> str:
        return self.name.capitalize()
