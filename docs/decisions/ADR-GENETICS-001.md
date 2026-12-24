# ADR-GENETICS-001 — Genome-backed organism phenotypes

- Project: EvoWorld
- Status: Accepted architecture; Task 3.2 merge pending
- Recorded: 2026-12-24
- Accepted technical baseline: `3f0bbf989146f4dbc609a1034e3e562bc7b5821e`

## Context

Task 3.1 introduced five bounded numerical genes independently of the simulation. Task 3.2 must make those genes authoritative for organism traits while preserving default behavior, deterministic random-number consumption, energy accounting and headless execution. The initial implementation exceeded the allowed runtime overhead, motivating targeted profiling and optimization.

## Decision

- Use an immutable frozen `Genome` dataclass as the single authoritative source of inherited traits. Expose speed, vision range, radius, basal rate and reproduction threshold through read-only organism properties.
- Keep dynamic state mutable and separate. Protect the genome reference for the lifetime of the organism using a genome-specific data descriptor installed after dataclass generation. Do not intercept unrelated attribute writes.
- Migrate the organism constructor to accept a genome rather than separate inherited trait parameters. Do not maintain a dual constructor interface.
- Initialize separate equal-valued genomes from Settings without random draws. Use shared `GENE_BOUNDS` and `validate_gene` in both Settings and Genome; retain integer initial radius while allowing fractional genome radii.
- Compute basal expenditure individually. Keep the finite nonnegative experimental multiplier separate from inherited genes; zero disables basal expenditure without invalidating genomes.
- Use temporary local caching in movement and food allocation only. Preserve exact contact, ranking, tie tolerance, RNG consumption, movement affordability and settlement order. Do not introduce persistent phenotype duplication.

## Alternatives and rationale

Duplicated mutable phenotype fields would simplify reads but permit inconsistent genotype and phenotype. Read-only properties avoid this. A global `__setattr__`/`__delattr__` guard was implemented initially but intercepted unrelated state changes. A simplified global setter was investigated and not adopted; the descriptor was selected after profiling and isolated measurements. Private storage with explicit constructor was a fallback, not implemented. The descriptor preserves the generated constructor and ordinary dataclass metadata while restricting normal genome reassignment.

Permissive legacy Settings validation was initially retained for compatibility, but allowed invalid genetic configurations to initialize with empty populations. Shared fail-fast validation resolves this inconsistency. Independent Genome validation remains essential for future offspring.

Persistent caches, spatial indexing, vectorization and parallelism were excluded from the optimization scope. Local caching avoids synchronization and invalidation complexity. Basal-loop alternatives were investigated but deferred because the performance benefit was not robust enough to justify changing the accepted implementation.

## Consequences

The genotype–phenotype mapping is direct and testable. Constructor callers must supply genomes rather than inherited trait arguments. Out-of-range initial genetic settings now fail immediately. The descriptor is an API guard, not a security mechanism. Explicit serialization and offspring construction will be required; dataclass replacement of organisms resets non-init age state. Food allocation caching depends on fixed positions and unique IDs during a single-threaded operation.

The accepted local regression is 782 tests, with 54 legacy scientific experiments and all three matched performance sessions passing. Median paired throughput is 97.39% relative to Task 3.1 (mandatory 90%, preferred 95%). The benchmark projection is not a complete genetic-state comparison; extend it in Task 3.5 or 3.8 without invalidating historical comparisons.

## Scope and follow-up

This ADR does not authorize sensory costs, reproduction, inheritance, mutation, initial variation, persistence or further optimization. Sensory maintenance follows [ADR-ENERGY-001](ADR-ENERGY-001.md). Future offspring should receive validated immutable genomes at construction. Scientific trade-offs and calibration remain future work. See the [Task 3.2 technical report](../task-3.2-genotype-phenotype.md) for implementation details and migration guidance.
