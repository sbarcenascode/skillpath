"""WCAG 2.1 contrast between colours, for checking which token pairings are readable."""

import re
from dataclasses import dataclass
from typing import Final, Self

AA_BODY_TEXT: Final = 4.5
AA_LARGE_TEXT: Final = 3.0
"""Text at 24px, or 18.66px bold, and larger."""

_HEX: Final = re.compile(r"#([0-9a-fA-F]{6})")
_RGBA: Final = re.compile(r"rgba\((\d+), (\d+), (\d+), ([\d.]+)\)")


@dataclass(frozen=True, slots=True)
class Color:
    """Channels from 0 to 255, alpha from 0 to 1."""

    red: float
    green: float
    blue: float
    alpha: float = 1.0

    @classmethod
    def parse(cls, css: str) -> Self:
        """Read `#rrggbb` or `rgba(r, g, b, a)`, the two forms the tokens use."""
        if match := _HEX.fullmatch(css):
            return cls(*bytes.fromhex(match[1]))
        if match := _RGBA.fullmatch(css):
            return cls(*(float(channel) for channel in match.groups()))
        raise ValueError(f"Not a colour the tokens use: {css!r}")

    def over(self, background: "Color") -> "Color":
        """The colour seen when this one is painted on an opaque background."""

        def mix(top: float, bottom: float) -> float:
            return top * self.alpha + bottom * (1 - self.alpha)

        return Color(
            mix(self.red, background.red),
            mix(self.green, background.green),
            mix(self.blue, background.blue),
        )

    @property
    def luminance(self) -> float:
        def linear(channel: float) -> float:
            value = channel / 255
            return (
                value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4
            )

        return (
            0.2126 * linear(self.red)
            + 0.7152 * linear(self.green)
            + 0.0722 * linear(self.blue)
        )


def contrast(text: Color, background: Color) -> float:
    """From 1 (none) to 21 (black on white). Translucent colours must be composited."""
    if text.alpha < 1 or background.alpha < 1:
        raise ValueError("Composite translucent colours with `over` first")
    lighter, darker = sorted((text.luminance, background.luminance), reverse=True)
    return (lighter + 0.05) / (darker + 0.05)
