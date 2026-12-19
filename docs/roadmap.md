# EvoWorld development roadmap

Status as of 2026-12-19; Task 2.5.6 is pending local acceptance and merge approval.

| Phase | Status | Scope |
|---|---|---|
| 1 — Foundation | Completed | Modular core, fixed steps, Pygame, initial world |
| 2 — Survival | Final review | Movement, food detection/consumption, energy, age, mortality |
| 3 — Genetics and reproduction | Not authorized | Genome, asexual reproduction, inheritance, mutation; review ADR-ENERGY-001 |
| 4 — Natural selection | Planned | Resource competition, population dynamics, adaptation |
| 5 — Complex ecosystem | Planned | Predation, defense, species and speciation |
| 6 — Advanced behavior | Planned | Neural networks, memory, cooperation |
| 7 — Complete application | Planned | UI, persistence, analytics, performance and testing |

The initial evolutionary MVP requires reproduction, inheritance and mutation in addition to the current survival model. Extinction is expected without reproduction. No phase transition is authorized by this document.

## Phase 2 checkpoints

Tasks 2.1–2.4 are integrated. Task 2.5.0 design approved; 2.5.1–2.5.5 accepted. Task 2.5.6 is a documentation-only release review. See [Task 2.5 report](task-2.5-aging-and-death.md) for exact commits, evidence and debt. Future work must preserve accepted energy accounting and review the deferred sensory expenditure decision before implementing it.
