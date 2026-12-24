# Task 3.1 — Genome representation

> Historical Task 3.1 report: merged at `3b31132` (643 tests). Task 3.2 supersedes the legacy Settings validation and integrates genomes into organisms; see [Task 3.2](task-3.2-genotype-phenotype.md).

Approved design: five numerical genes, immutable dataclass, inclusive bounds,
asexual reproduction in a later task. No simulation integration in this task.

| Gene | Default | Minimum | Maximum |
|---|---:|---:|---:|
| speed | 40 | 0 | 120 |
| vision_range | 100 | 0 | 300 |
| radius | 6 | 1 | 20 |
| basal_metabolic_rate | 0.5 | 0.1 | 2 |
| reproduction_threshold | 150 | 50 | 500 |

Settings remains the source of defaults. Genome.from_settings validates all
five genes. Legacy settings retain their existing validation for compatibility;
settings outside genetic bounds cannot be converted into a genome. The new
reproduction threshold is validated at settings construction as well.
The bounds are engineering constraints, not calibrated biological limits.
A numerical genome is a simplified genotype; phenotype integration, sensory
expenditure, reproduction and mutation are deferred to later tasks.

Run `python -m pytest -q tests/test_genome.py` and `python -m pytest -q`.
Local acceptance and merge remain pending.
