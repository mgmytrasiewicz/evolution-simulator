# Task 2.5.5 — Scientific verification

Run `python -m scripts.calibrate_energy` and `python -m scripts.verify_mortality`.
The original six controlled and 24 population runs are retained. The latter
use three seeds, eight treatments, and checkpoints at 60, 120 and 180 seconds.
E9 independently measures matched food densities at 90 seconds. These are
exploratory comparisons, not evidence of evolution or universal monotonicity.
Survivor statistics are undefined after extinction; medians exclude undefined
seed observations. Population and survival statistics include all seeds.
Energy tolerances and exact-zero starvation are unchanged. Near-zero depletion
and actual death are separately reported. Controlled tests use default reserves
and lifespan and a large world with no turning or food. The extra two ticks
are an experimental observation window, not a mortality tolerance.
Production code is unchanged. See accompanying execution logs for results.
