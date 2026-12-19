# Pull request draft — Phase 2 Task 2.5: Aging and death

Base: main. Compare: feature/phase-2-task-2.5-aging-death.
Status: draft; local final verification, review and explicit merge approval pending.

## Summary

- Add integer-step chronological age and configurable 300-second lifespan.
- Classify exact-zero starvation and old age with starvation precedence.
- Safely remove organisms after feeding, expenditure and age advancement; retain immutable latest-step records and cumulative counts.
- Extend the energy ledger with mortality outflow; preserve movement and feeding mechanics.
- Adapt calibration for dynamic populations, stable IDs and undefined survivor statistics; add E1–E10.
- Consolidate documentation and roadmap without changing production behavior in 2.5.6.

## Verification evidence

Accepted checkpoint 4b1f143: user-reported 579 tests, E1–E10, 30 calibration runs, 8 energy and 6 food scenarios, GUI passed. Final reconstructed review: 575 headless tests, one skipped graphical module, all scientific groups and calibration cases passed (calibration split after timeout), energy and food passed. See [consolidated report](task-2.5-aging-and-death.md). Add final local outputs and documentation commit before requesting merge.

## Review checklist

- [ ] Correct base/compare branches and complete diff reviewed
- [ ] Final documentation commit and clean tree confirmed
- [ ] 579 local tests and all verification scripts pass
- [ ] GUI mortality/extinction verified
- [ ] No unintended files, production changes in documentation commit or relaxed tolerances
- [ ] Known limitations reviewed
- [ ] Explicit Task 2.5.6 acceptance and merge approval obtained

No reproduction, genetics, mutation, sensory expenditure or unrelated refactoring. Do not merge automatically. Squash merge is proposed only after approval and successful review.
