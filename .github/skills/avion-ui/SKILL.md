---
name: avion-ui
description: "Use for AVION frontend, Jinja templates, CSS, responsive layouts, accessibility, and visual review. Produces restrained, operational, minimal interfaces without AI-dashboard decoration."
argument-hint: "Describe the UI surface or change"
user-invocable: true
disable-model-invocation: false
---

# AVION UI

Use this skill for HTML, Jinja, CSS, and FastAPI UI changes in AVION.

## Visual rules

- Use a neutral, light workspace with clear borders and restrained shadow.
- Prefer system fonts, compact spacing, tabular values, and medium contrast.
- Use one muted teal accent only for selected or actionable elements.
- Avoid gradients, glass effects, excessive rounded corners, decorative icons, and oversized metric cards.
- Do not imply data, missions, runs, or alerts that do not exist.
- Preserve the advisory-only and no-command boundaries in labels and copy.

## Page structure

- Fixed desktop rail, compact mobile rail or header.
- Page heading with a short operational description.
- One primary information region.
- Supporting context in bordered panels, not floating cards.
- Plain tables and lists for datasets and runs.
- Explicit empty states that explain what is not available and what happens next.

## Accessibility

- Maintain keyboard-visible focus.
- Preserve semantic heading order and navigation landmarks.
- Use descriptive labels and visible status text, not color alone.
- Do not hide meaningful content below hover-only interactions.
- Minimum 4.5:1 text contrast for normal text.
- Support 320 px mobile widths and 200% zoom.

## Procedure

1. Inspect the active Jinja template and `app.css`.
2. Keep server data explicit and pass it through the existing FastAPI context.
3. Implement only the requested surface.
4. Verify desktop, tablet, and narrow-width behavior.
5. Run the web tests and the UI baseline checker.
6. Test `/`, `/datasets`, `/runs`, `/advisories`, and `/api/health`.

## Review checklist

- No simulated operational values.
- No AI-like badges, sparkle motifs, generated-asset language, or command controls.
- No horizontal overflow at narrow widths.
- No inaccessible low-contrast text.
- No visual change that conflicts with the advisory-only boundary.
