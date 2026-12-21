# EvoWorld development roadmap

Status as of 2026-12-20; v0.2.0 approved, Phase 3 authorized.

| Phase | Status | Scope |
|---|---|---|
| 1 — Foundation | Completed | Modular core, fixed steps, Pygame, initial world |
| 2 — Survival | Completed | Movement, food detection/consumption, energy, age, mortality |
| 3 — Genetics and reproduction | In progress | Genome, asexual reproduction, inheritance, mutation; review ADR-ENERGY-001 |
| 4 — Natural selection | Planned | Resource competition, population dynamics, adaptation |
| 5 — Complex ecosystem | Planned | Predation, defense, species and speciation |
| 6 — Advanced behavior | Planned | Neural networks, memory, cooperation |
| 7 — Complete application | Planned | UI, persistence, analytics, performance and testing |

The initial evolutionary MVP requires reproduction, inheritance and mutation in addition to the current survival model. Extinction is expected without reproduction. Phase 3 has been authorized by the project owner.

## Phase 2 checkpoints

Tasks 2.1–2.4 are integrated. Task 2.5.0 design approved; 2.5.1–2.5.5 accepted. Task 2.5.6 is a documentation-only release review. See [Task 2.5 report](task-2.5-aging-and-death.md) for exact commits, evidence and debt. Future work must preserve accepted energy accounting and review the deferred sensory expenditure decision before implementing it.

## Phase 3 checkpoints

3.1 Genome representation; 3.2 genotype–phenotype integration; 3.3 sensory energy expenditure; 3.4 asexual reproduction; 3.5 inheritance and mutations; 3.6 initial genetic variation; 3.7 genetic and population analytics; 3.8 integration, scientific verification and release. Task 3.1 implementation awaits local acceptance.
