---
name: design-system
description: How Skillpath's pages are styled with the Blureffect design system - the token tiers and their build, role-first styling rules, brand utilities, type and motion, and the contrast tests. Load before any change to a template or to the CSS.
---

# Design system: Blureffect brand, token first

Pages are Jinja templates in `src/skillpath/web/templates/`, styled by two files in
`src/skillpath/web/static/`: `tokens.css` (generated) and `style.css` (hand-written).

## The token pipeline (never edit the generated file)

```
design_tokens/tokens/{primitives,semantic,theme}.json
  -> make tokens   (runs design_tokens/build.py)
  -> src/skillpath/web/static/tokens.css   (generated, committed)
  -> src/skillpath/web/static/style.css    (fonts, composed tokens, utilities, components)
```

- **primitives**: raw ramps (slate, indigo, amber, green, blue, red at 50-950), canvas,
  gradient stops, shadows, radii, spacing, type scale.
- **semantic**: roles such as `--color-background-raised` or `--color-text-secondary`.
  Page styles use roles, never ramps, so a rebrand edits JSON and nothing else.
- **theme**: component tokens (`--button-*`, `--input-*`, `--alert-*`, `--tags-*`).
  Buttons are pills (`--radius-full`).
- After editing a token file, run `make tokens` and commit the regenerated CSS with it.
  `tests/design_tokens/test_build.py` fails while it is stale, on purpose.

## Styling rules, in the order to reach for them

1. Semantic roles: `--color-text-secondary`, `--color-background-raised`, `--color-border-default`.
2. Component tokens, only inside that component's rules.
3. Primitives only where no role exists (the hero gradient stops, `::selection`).
4. Never a hex literal or a raw font family in `style.css` or a template.

## Colour: the 500/600 rule

One accent, periwinkle indigo, on a warm off-white canvas with slate neutrals. The raw
hues at 500 fail WCAG AA under white text, so solid fills that carry white text use the
**600** step; 500 is for lines, dots, washes and gradient stops. Accent text is
indigo-700. `tests/design_tokens/test_contrast.py` pins every pairing the pages use,
resolved from the real tokens: a new text-on-surface pairing gets a pin first.

## Brand utilities (in style.css)

- `.eyebrow`: UPPERCASE JetBrains Mono, wide tracking. Every eyebrow, data label and
  category label is mono; ` · ` separates parts. This mono/sans split is a brand trait.
- `.text-gradient-hero`: the indigo, violet and magenta gradient, for a headline's payoff
  words only. Its lightest stop passes AA as large text and fails as body text.
- `.glass`: frosted pill, for floating pills and small overlays only.
- `.dot`: status is a coloured dot plus a mono label, never an emoji.
- Pills for actions and badges; soft squircles (`--radius-lg`, `--radius-md`) for cards
  and fields. One `.primary` button per page: the next thing to do.

## Type and motion

- Inter for text and JetBrains Mono for labels, self-hosted in `static/fonts/` under the
  SIL Open Font License. Headlines are bold, tight and in sentence case.
- Motion uses 120, 200 or 360ms with `--ease-standard`; press moves 1px down, with no
  scaling and no bounce. `prefers-reduced-motion` turns it off.
- Focus is the 3px indigo ring, `--shadow-ring`.

## Voice

Confident and concrete: setup-and-turn headlines ("Learn what your goal needs. Skip what
you know."), sentence case, numbers over adjectives, no emoji.
