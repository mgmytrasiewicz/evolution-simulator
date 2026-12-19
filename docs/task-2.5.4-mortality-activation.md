# Task 2.5.4 — Mortality activation

Baseline: user-reported commit 7d54ee8, 566 tests. Reconstructed from archives.
Automatic mortality follows feeding, expenditure and age advancement. Latest
records and outflow reset each step; cumulative counters persist. Remaining
energy is an outflow, not recycled. No new settings or random draws.

Regression changes: test_aging replaces inactive mortality expectation with
lifespan boundary and frozen age after removal; test_mortality checks automatic
classification and no subsequent aging; test_lifecycle reads automatic records
rather than manually removing twice; test_energy_integration preserves all
movement and debit assertions and expects zero-energy organisms to be removed.
Energy verification retains both tolerances and scenarios, adds mortality to
both balances, replaces constant population with population plus deaths, and
checks deterministic mortality statistics. Legacy food script unchanged.

12 new cases; 574 headless passed, one graphical module skipped. Expected full
suite 578. Energy scenarios 8/8, food scenarios 6/6. Maximum cumulative residual
1.09e-10 EU. Full calibration script still assumes fixed population and must be
adapted in Task 2.5.5 before use. GUI not verified here. Direct manual population
mutation bypasses counters; invariants apply to normal simulation execution.
Updates remain nontransactional on unexpected exceptions. Custom organism rate
consistency remains caller responsibility.
