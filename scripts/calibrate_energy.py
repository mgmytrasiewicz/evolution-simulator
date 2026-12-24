"""Reproducible, headless metabolism experiments (no changes to defaults)."""

from dataclasses import replace
import math
from statistics import median

from organisms.mortality import DeathCause, classify_death
from simulation.settings import DEFAULT_SETTINGS
from simulation.simulation import Simulation


SEEDS = (42, 123, 999)
CHECKPOINT_SECONDS = (60, 120, 180)
DENSITIES = (0, 100, 200, 400)


def check_balance(sim: Simulation, initial: float) -> float:
    """Check the closed-system ledger and return its absolute residual (EU)."""
    accounted = math.fsum((
        sim.total_stored_energy,
        sim.cumulative_basal_expenditure,
        sim.cumulative_movement_expenditure,
        sim.cumulative_mortality_energy_outflow,
    ))
    residual = abs(initial - accounted)
    assert math.isclose(initial, accounted, rel_tol=1e-9, abs_tol=1e-8)
    assert abs(sim.last_energy_balance_residual) <= max(1e-8, initial * 1e-9)
    return residual


def controlled_depletion(speed: float, rate: int, basal: float,
                         cost: float) -> tuple[float, float, float]:
    """Compare exact theory to simulated depletion, free of food and walls."""
    settings = replace(
        DEFAULT_SETTINGS, initial_population=1, initial_food_count=0,
        movement_speed=speed,
        world_width=20000, world_height=20000, turn_rate=0,
        updates_per_second=rate, basal_metabolism_multiplier=basal / DEFAULT_SETTINGS.basal_metabolic_rate,
        movement_energy_cost=cost,
    )
    sim = Simulation(settings)
    organism = sim.population.organisms[0]
    organism.position = (100.0, 100.0)
    organism.heading = 0.0
    expenditure_rate = basal + cost * speed
    theoretical = organism.energy / expenditure_rate
    max_error = 0.0
    depleted_at = None
    # Extra ticks allow a partial final movement and verify stationary depletion.
    for _ in range(math.ceil(theoretical * rate) + 2):
        before = organism.position
        reserve = organism.energy
        sim.update()
        expected = max(0.0, 100.0 - expenditure_rate * sim.elapsed_time)
        max_error = max(max_error, abs(organism.energy - expected))
        assert math.isclose(organism.energy, expected, rel_tol=0.0, abs_tol=1e-8)
        distance = math.dist(before, organism.position)
        assert math.isclose(sim.last_movement_expenditure, cost * distance,
                            abs_tol=1e-8)
        assert math.isclose(sim.last_basal_expenditure,
                            min(reserve, basal * sim.timestep), abs_tol=1e-8)
        if reserve == 0 and cost > 0:
            assert distance == 0
        if organism.energy <= 1e-8 and depleted_at is None:
            depleted_at = sim.elapsed_time
        check_balance(sim, 100.0)
        if sim.last_death_records:
            assert sim.last_death_records[0].cause is DeathCause.STARVATION
            assert organism.energy == 0
            assert not sim.population.organisms
            death_at = sim.elapsed_time
            break
        assert sim.population.organisms == [organism]
    assert depleted_at is not None
    assert sim.cumulative_starvation_deaths == 1
    assert theoretical - 1e-8 <= depleted_at <= theoretical + sim.timestep + 1e-8
    print(f"PASS speed={speed:g} Hz={rate} basal={basal:g} cost={cost:g} "
          f"theory={theoretical:.6f}s measured={depleted_at:.6f}s "
          f"death={death_at:.6f}s max energy error={max_error:.3g} EU")
    return theoretical, depleted_at, max_error


def matched_scene(seed: int, food_count: int, basal: float,
                  cost: float) -> Simulation:
    """Give each treatment the same initial organisms, RNG and nested food pool."""
    # Generate the largest food pool first because the shared RNG also initializes
    # organisms. Subset it before t=0; do not introduce resources during a run.
    settings = replace(
        DEFAULT_SETTINGS, random_seed=seed, initial_food_count=max(DENSITIES),
        basal_metabolism_multiplier=basal / DEFAULT_SETTINGS.basal_metabolic_rate, movement_energy_cost=cost,
    )
    sim = Simulation(settings)
    sim.environment.food[:] = sim.environment.food[:food_count]
    # The settings record the actual initial count for this experimental scene.
    sim.settings = replace(settings, initial_food_count=food_count)
    return sim


def summarize(sim: Simulation) -> dict[str, float | None]:
    """Read energy statistics without altering live simulation state."""
    energies = [organism.energy for organism in sim.population.organisms]
    return {
        "mean": math.fsum(energies) / len(energies) if energies else None,
        "median": median(energies) if energies else None,
        "minimum": min(energies) if energies else None,
        "maximum": max(energies) if energies else None,
        "active": len(energies),
        "survival": len(energies) / sim.settings.initial_population if sim.settings.initial_population else None,
        "deaths": sim.cumulative_deaths,
        "starvation": sim.cumulative_starvation_deaths,
        "old_age": sim.cumulative_old_age_deaths,
        "mortality": sim.cumulative_mortality_energy_outflow,
        "depleted": sum(energy <= 1e-8 for energy in energies),
        "food_left": len(sim.environment.food),
        "basal": sim.cumulative_basal_expenditure,
        "movement": sim.cumulative_movement_expenditure,
    }


def population_experiment(seed: int, food_count: int, basal: float,
                          cost: float) -> dict[int, dict[str, float | None]]:
    """Check invariants at every step and report fixed-time snapshots."""
    sim = matched_scene(seed, food_count, basal, cost)
    initial = sim.total_stored_energy
    assert initial == 100 * 100 + food_count * 25
    max_residual = 0.0
    previous_food = food_count
    snapshots = {}
    rate = sim.settings.updates_per_second
    for step in range(1, CHECKPOINT_SECONDS[-1] * rate + 1):
        previous = {o.organism_id: (o, o.position, o.energy)
                    for o in sim.population.organisms}
        sim.update()
        organisms = sim.population.organisms
        assert len(organisms) + sim.cumulative_deaths == 100
        assert sim.cumulative_deaths == sim.cumulative_starvation_deaths + sim.cumulative_old_age_deaths
        survivors = {o.organism_id for o in organisms}
        deaths = {r.organism_id for r in sim.last_death_records}
        assert not survivors & deaths
        assert survivors | deaths == previous.keys()
        assert all(classify_death(o) is None for o in organisms)
        assert sim.last_mortality_energy_outflow == math.fsum(r.energy_at_death for r in sim.last_death_records)
        assert len(sim.environment.food) <= previous_food
        previous_food = len(sim.environment.food)
        max_residual = max(max_residual, check_balance(sim, initial))
        distances = []
        for o, position, reserve in previous.values():
            assert math.isfinite(o.energy) and o.energy >= 0
            assert sim.world.is_position_inside(o.position)
            distance = math.dist(position, o.position)
            distances.append(distance)
            assert distance <= o.speed * sim.timestep + 1e-8
            budget = max(0.0, reserve - basal * sim.timestep)
            assert cost * distance <= budget + 1e-8
        assert math.isclose(sim.last_movement_expenditure,
                            cost * math.fsum(distances),
                            rel_tol=1e-9, abs_tol=1e-8)
        if step % rate == 0 and step // rate in CHECKPOINT_SECONDS:
            snapshots[step // rate] = summarize(sim)
    print(f"PASS seed={seed} food={food_count} basal={basal:g} cost={cost:g} "
          f"max residual={max_residual:.3g} EU")
    return snapshots


def defined_median(values: list[float | None]) -> float | None:
    """Aggregate only defined observations; extinction is not zero energy."""
    defined = [v for v in values if v is not None]
    return median(defined) if defined else None

def main() -> None:
    print("CONTROLLED DEPLETION")
    for rate in (15, 30, 60):
        for speed in (0.0, 40.0):
            controlled_depletion(speed, rate, 0.5, 0.02)

    print("\nPOPULATION EXPERIMENTS")
    # Change one factor at a time around the default (200, 0.5, 0.02).
    treatments = [(count, 0.5, 0.02) for count in DENSITIES]
    treatments += [(200, 0.25, 0.02), (200, 1.0, 0.02),
                   (200, 0.5, 0.01), (200, 0.5, 0.04)]
    for food_count, basal, cost in treatments:
        results = [population_experiment(seed, food_count, basal, cost)
                   for seed in SEEDS]
        print(f"SUMMARY food={food_count} basal={basal:g} cost={cost:g}")
        print("seconds | mean | median | min | max | depleted | food left "
              "| basal EU | movement EU | active | survival | deaths | starvation | old age | mortality EU (median across defined seeds)")
        for seconds in CHECKPOINT_SECONDS:
            rows = [result[seconds] for result in results]
            keys = ("mean", "median", "minimum", "maximum", "depleted",
                    "food_left", "basal", "movement", "active", "survival",
                    "deaths", "starvation", "old_age", "mortality")
            values = [defined_median([row[key] for row in rows]) for key in keys]
            print(f"{seconds:7d} | " + " | ".join(f"{v:.4f}" if v is not None else "N/A" for v in values))
    print("\nAll 6 controlled and 24 population experiments passed.")


if __name__ == "__main__":
    main()
