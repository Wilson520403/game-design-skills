# Changelog

All notable changes to this repository are documented here.

## 1.2.0 — 2026-08-30

### Fixed

- Made YAML parsing deterministic regardless of whether PyYAML is installed.
- Quoted YAML 1.1 ambiguous strings such as `yes`, `no`, `on`, and `off`.
- Rejected duplicate keys in both JSON and YAML payloads.
- Added strict consumer-boundary validation for every `--from-payload` workflow.
- Preserved custom fall multipliers and downstream gravity through Contract 2 → Contract 3 piping.
- Added cross-field kinematic, spatial ordering, integer-count, lens-id, and rubric consistency validation.
- Prevented non-finite JSON output and converted extreme numeric failures into clean CLI errors.
- Replaced the misleading economy YAML export with a round-trippable `EconomySimulationConfig` contract.
- Serialized the 12-dimension balance rubric in FullSystemAudit v1.1 and connected risk dimensions to lens selection and Tune recommendations.
- Corrected pacing peak detection to use the final equal-height peak and rejected underspecified pacing curves.
- Recomputed Unity terminal velocity when editable jump parameters change.
- Removed current-working-directory module loading from the installed orchestrator launcher.

### Changed

- Split the root CLI dispatcher into command handlers.
- Moved the 113-lens catalog into `art-of-game-design/references/lenses-data.json`.
- Standardized strict JSON output helpers and standalone/root feel output keys.
- Added source provenance, calibration guidance, and prototype-stage positioning across reference manuals.
- Expanded CI and regression coverage for Windows, optional PyYAML environments, documentation links, and repaired edge cases.
