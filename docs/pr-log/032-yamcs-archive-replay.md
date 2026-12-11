# PR #32: Read-only Yamcs Parameter Archive replay and evidence UI
Branch: `feat/yamcs-adapter` | Issues: #25

**Goal:** Prove a read-only ground-archive replay boundary with Yamcs alongside the existing BIRDS EPS workbook workflow, without enabling any command or uplink path.

**Done:**
- `YamcsArchiveAdapter` (`src/avion/plugins/yamcs/`) mapping Yamcs `ParameterArchive` records into distinct `.ENG` and `.RAW` canonical observations with MDB units, UTC normalisation, `MISSING` record preservation, non-finite IEEE-754 float rejection, and separation of `AcquisitionStatus` (`DataQuality`) from `MonitoringResult`/`RangeCondition` (`limit_violation` metadata).
- `IntervalReplayRequest` and `replay_interval()` (`src/avion/core/interval_replay.py`) producing deterministic `avion-interval-replay-manifest/1` JSON manifests, guarded by `tests/test_replay_golden.py` so existing BIRDS `run_id` values remain unchanged.
- `avion replay-yamcs` and `avion sources` CLI commands with explicit exit codes (`0` OK, `1` no data, `2` usage, `3` source unavailable).
- Static AST and runtime allowlist boundary tests (`tests/test_yamcs_boundary.py`) enforcing zero Yamcs commanding, link-control, processor-write, or parameter-write calls across plugin, CLI, and web service code.
- Optional pinned Docker Compose service (`yamcs`, Yamcs `5.14.2`) with telemetry-only `avion-eps` XTCE 1.2 MDB (`yamcs/mdb/avion-eps.xml`) and external UDP test packet feeder (`yamcs/sim/send_eps_packets.py` + opt-in local web harness behind `AVION_ENABLE_TEST_HARNESS=true`).
- Top telemetry source switcher on `/datasets` and `/runs`, archive-window presets (`latest_10`..`latest_100`, `last_session`, saved manifest intervals), and interactive SVG telemetry trace with limit-violation indicators and point-evidence inspector.

**Not done / limitations:**
- Live streaming subscriptions (`WebSocketClient`) are excluded in favour of bounded `ParameterArchive` queries for deterministic replay.
- Automated fault detection, diagnosis, and health scoring remain deferred behind the `#17` operator usefulness review gate.

**Next:** Structured operator review (`#17`) and generic CSV telemetry adapter (`#26`).
