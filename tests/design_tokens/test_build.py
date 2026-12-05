import json
from pathlib import Path

import pytest
from design_tokens.build import (
    OUTPUT,
    TIERS,
    TokenError,
    load_tokens,
    render_css,
    resolve,
)


def test_the_committed_css_matches_the_token_files() -> None:
    """Fails after a token edit until `make tokens` has been run."""
    assert OUTPUT.read_text(encoding="utf-8") == render_css(load_tokens())


def test_references_stay_references_so_a_primitive_moves_every_role() -> None:
    tokens = {"color-ink": "#0f172a", "color-text-primary": "{color.ink}"}

    assert "--color-text-primary: var(--color-ink);" in render_css(tokens)
    assert resolve(tokens, "color-text-primary") == "#0f172a"


def write_tiers(folder: Path, primitives: object) -> None:
    for tier in TIERS:
        content = primitives if tier == "primitives" else {}
        (folder / f"{tier}.json").write_text(json.dumps(content))


def test_tool_names_become_css_and_alpha_hex_becomes_rgba(tmp_path: Path) -> None:
    write_tiers(
        tmp_path,
        {
            "font": {"weight": {"bold": {"value": "DemiBold", "type": "text"}}},
            "shadow": {"value": "#0f172a0d", "type": "color", "comment": "ignored"},
        },
    )

    assert load_tokens(tmp_path) == {
        "font-weight-bold": "600",
        "shadow": "rgba(15, 23, 42, 0.05)",
    }


@pytest.mark.parametrize(
    "tokens",
    [{"a": "{missing}"}, {"a": "{b}", "b": "{a}"}],
    ids=["unknown", "circular"],
)
def test_broken_references_are_errors(tokens: dict[str, str]) -> None:
    with pytest.raises(TokenError):
        resolve(tokens, "a")


def test_an_unknown_reference_cannot_reach_the_css() -> None:
    with pytest.raises(TokenError):
        render_css({"a": "{missing}"})
