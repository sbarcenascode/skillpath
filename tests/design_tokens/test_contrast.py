"""Readable pairings, pinned against the real token values.

If a token change makes a pairing the pages use unreadable, a test here fails
before anyone sees it. Each pin names the roles, not the hex, so it follows
the tokens.
"""

import pytest
from design_tokens.build import load_tokens, resolve
from design_tokens.contrast import AA_BODY_TEXT, AA_LARGE_TEXT, Color, contrast

TOKENS = load_tokens()
WHITE = Color(255, 255, 255)


def color(name: str, on: str = "color-background-raised") -> Color:
    """A token's colour as seen on a surface, so translucent washes count too."""
    surface = Color.parse(resolve(TOKENS, on))
    return Color.parse(resolve(TOKENS, name)).over(surface)


def test_the_formula_matches_the_known_extremes() -> None:
    assert contrast(WHITE, WHITE) == pytest.approx(1)
    assert contrast(Color(0, 0, 0), WHITE) == pytest.approx(21)


@pytest.mark.parametrize(
    "surface", ["color-background-base", "color-background-raised"]
)
@pytest.mark.parametrize(
    "text",
    [
        "color-text-primary",
        "color-text-secondary",
        "color-text-tertiary",
        "color-text-accent",
        "color-text-success",
        "input-color-text-label",
    ],
)
def test_page_text_is_readable_on_the_page_and_on_cards(
    text: str, surface: str
) -> None:
    assert contrast(color(text, surface), color(surface)) >= AA_BODY_TEXT


@pytest.mark.parametrize(
    "fill",
    [
        "button-color-primary-background-default",
        "button-color-primary-background-hover",
        "button-color-primary-background-pressed",
    ],
)
def test_white_button_labels_are_readable_in_every_state(fill: str) -> None:
    label = color("button-color-primary-text-default")
    assert contrast(label, color(fill)) >= AA_BODY_TEXT


def test_the_raw_brand_indigo_is_too_light_for_white_text() -> None:
    """Why filled buttons and badges use the 600 step, and 500 is for lines and dots."""
    assert contrast(WHITE, color("color-indigo-500")) < AA_BODY_TEXT


@pytest.mark.parametrize(
    ("text", "surface"),
    [
        ("color-text-accent", "color-background-accent-subtle"),
        ("color-text-primary", "color-background-warning-subtle"),
        ("color-text-primary", "color-background-informative-subtle"),
        ("alert-color-text-copy", "color-background-warning-subtle"),
        ("alert-color-text-copy", "color-background-informative-subtle"),
        ("color-text-secondary", "color-background-accent-subtle"),
    ],
    ids=[
        "next-badge",
        "warning-alert-title",
        "info-alert-title",
        "warning-alert-copy",
        "info-alert-copy",
        "chosen-goal",
    ],
)
def test_text_on_tinted_surfaces_is_readable(text: str, surface: str) -> None:
    assert contrast(color(text), color(surface)) >= AA_BODY_TEXT


def test_the_lightest_grey_is_too_light_for_the_accent_wash() -> None:
    """Why a chosen goal's labels switch to the secondary grey."""
    tertiary = color("color-text-tertiary")
    assert contrast(tertiary, color("color-background-accent-subtle")) < AA_BODY_TEXT


def test_the_hero_gradient_is_for_headlines_only() -> None:
    """Its lightest stop passes as large text and fails as body text."""
    lightest = contrast(color("color-magenta"), WHITE)
    assert AA_LARGE_TEXT <= lightest < AA_BODY_TEXT


def test_translucent_colours_must_be_composited_first() -> None:
    with pytest.raises(ValueError, match="Composite"):
        contrast(Color(0, 0, 0, alpha=0.5), WHITE)
