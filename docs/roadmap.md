# EvoWorld development roadmap

Status at Task 3.2.5.3 documentation integration: v0.2.0 released; Phase 3 in progress; Task 3.2 implementation accepted, merge pending.

| Phase | Status | Scope |
|---|---|---|
| 1 — Foundation | Completed | Modular core, fixed steps, Pygame, initial world |
| 2 — Survival | Completed | Movement, food detection/consumption, energy, age, mortality |
| 3 — Genetics and reproduction | In progress | Genome, phenotype, sensory expenditure, asexual reproduction, inheritance, mutation and analytics |
| 4 — Natural selection | Planned | Resource competition, population dynamics, adaptation |
| 5 — Complex ecosystem | Planned | Predation, defense, species and speciation |
| 6 — Advanced behavior | Planned | Neural networks, memory, cooperation |
| 7 — Complete application | Planned | UI, persistence, analytics, performance and testing |

The initial evolutionary MVP requires reproduction, inheritance and mutation in addition to the current survival model. Extinction is expected without reproduction. Phase 3 has been authorized by the project owner.

## Phase 2 checkpoints

Phase 1 completed at `v0.1.0` (59 tests). Phase 2 completed at `v0.2.0`, commit `34befaa` (579 tests). See [Task 2.5 report](task-2.5-aging-and-death.md) for historical evidence and debt. Future work must preserve accepted energy accounting and review [ADR-ENERGY-001](decisions/ADR-ENERGY-001.md) before sensory expenditure implementation.

## Phase 3 checkpoints

| Task | Scope | Status |
|---|---|---|
| 3.1 | Genome representation | Merged at `3b31132`; 643 tests |
| 3.2 | Genotype–phenotype integration | Implementation accepted at `3f0bbf9`; 782 tests; merge pending |
| 3.3 | Sensory energy expenditure | Next, subject to Task 3.2 closure and design approval |
| 3.4 | Asexual reproduction | Planned |
| 3.5 | Inheritance and mutations | Planned |
| 3.6 | Initial genetic variation | Planned |
| 3.7 | Genetic and population analytics | Planned |
| 3.8 | Integration, scientific verification and release | Planned (`v0.3.0` after acceptance) |

## Task 3.2 documentation and integration

| Checkpoint | Status |
|---|---|
| 3.2.5.0 | Design approved |
| 3.2.5.1 | Technical documentation accepted |
| 3.2.5.2 | Scientific documentation accepted |
| 3.2.5.3 | Project documentation integration; local acceptance pending |
| 3.2.5.4 | Final release verification pending |
| 3.2.5.5 | Pull request review pending |
| 3.2.5.6 | Explicit merge authorization and closure pending |

See [Task 3.1](task-3.1-genome.md), [Task 3.2](task-3.2-genotype-phenotype.md) and [ADR-GENETICS-001](decisions/ADR-GENETICS-001.md). Accepted Task 3.2 evidence includes 54/54 legacy cases, 14/14 dedicated genetic/interaction tests, 3,612 projected-state comparisons and median paired throughput 97.39%. R03 documentation consistency awaits local acceptance; R04 incomplete genetic-state projection remains deferred to Task 3.5 or 3.8 subject to approval. Scientific limitations SL-01–SL-10 are recorded in the Task 3.2 report. No new biological mechanisms are authorized by documentation integration.
