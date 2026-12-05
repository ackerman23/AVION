# Contributing to AVION

AVION contributions must preserve the advisory-only boundary and the source-
agnostic core. Open or link an issue before implementation, and keep changes
focused on one plugin or adapter.

## 1. Before you start

- Read `AVION-SCP-001` and `AVION-EXT-001`.
- Use an existing P3 issue (#24-#29) or open a scoped issue.
- Verify the source license and redistribution terms.
- Do not include credentials, mission secrets or sensitive data.
- Do not add command, uplink or actuator endpoints.

## 2. Adapter work

Implement source adapters outside `src/avion/core`.

Every adapter must:

- Expose `source_id` and read-only `read()`.
- Preserve source commit/file/packet/row provenance.
- Record the workbook, mapping or mission-database version.
- Keep raw and engineering values distinct.
- Explicitly map units and time basis.
- Report unsupported or missing fields.
- Validate source hashes when an immutable source is used.
- Never mutate source files.

## 3. Plugin work

Implement subsystem plugins in `src/avion/plugins/<subsystem>`.

Every plugin must:

- Use `plugin_id` and `version`.
- Accept canonical `TelemetryObservation` values.
- Implement `analyze()` through the existing protocol.
- Return evidence or no result for insufficient data.
- Keep equations and limits documented.
- Reference the validation or synthetic-test basis.
- Never emit a fault, health or command claim without an approved basis.

## 4. Tests

Add focused tests for behavior introduced by the change:

```bash
uv sync --extra dev
uv run pytest -q
make baseline
```

At minimum:

- Test unmapped/blank/invalid source fields.
- Test missing or reversed time and row ranges.
- Test unknown registry IDs.
- Test that source-specific code does not leak into core.
- Test that no command or actuation method is exposed.

## 5. Pull requests

Every change needs a pull request. The owner reviews and approves changes to
`main`. Include issue number, scope, tests, known limitations and data/licenses.
Never merge a PR that bypasses the baseline workflow or changes scope silently.
