# ADR-ENERGY-001 — Sensory Energy Expenditure

- Project: EvoWorld
- Approved: 2026-12-13
- Status: Accepted; implementation deferred to Phase 3
- Calibration: Phase 4
- Accepted baseline: c00bcbe, feature/energy-expenditure

## Context
Vision range improves resource detection but currently has no direct energetic cost. A sensory maintenance cost introduces a plausible evolutionary trade-off without scripting evolutionary outcomes.

## Decision
Use a normalized linear continuous sensory expenditure model in Phase 3:

`E_vision = k_v * (vision_range / reference_vision_range) * dt`

Provisional parameters: reference vision range 100 world units; reference expenditure rate 0.1 EU/s; exponent 1.0. These are experimental values subject to calibration, not measured biological constants. Quadratic costs may be investigated in Phase 4 but are not an approved production requirement.

## Implementation requirements
- Centralized validated configuration, including a zero-cost option.
- Include sensory expenditure in maintenance budgeting before movement.
- Reuse safe spending and energy accounting mechanisms.
- Support inherited and mutated vision range.
- Preserve reproducibility and add automated tests.
- Define insufficient-energy sensory behavior and maintenance settlement priority before implementation.

## Consequences
Longer vision carries a higher maintenance cost. Selection outcomes must emerge from resource availability, inheritance, variation and differential reproductive success. Phase 4 experiments should compare costs and environments across multiple seeds.

## Scope protection
No change to Task 2.4 code, configuration, acceptance criteria, or schedule. Complete Tasks 2.4.6–2.4.9 under the existing approved design. Existing defaults remain basal rate 0.5 EU/s and movement cost 0.02 EU/world unit.

## Documentation
Recommended repository location: docs/decisions/ADR-ENERGY-001.md (subject to existing documentation conventions). Add a reference to the scientific roadmap during documentation maintenance. This standalone record does not itself modify the repository.
