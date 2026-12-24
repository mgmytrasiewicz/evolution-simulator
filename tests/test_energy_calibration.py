"""Regression checks for the profiled fast paths and experiment setup."""

from dataclasses import replace
import math

import pytest

from environment.food import Food
from organisms.genome import Genome
from organisms.organism import Organism
from scripts.calibrate_energy import matched_scene, summarize
from simulation.geometry import circles_touch
from simulation.settings import DEFAULT_SETTINGS
from simulation.simulation import Simulation


@pytest.mark.parametrize("basal,cost", [(0, 0), (0.5, 0), (0, 0.02), (0.5, 0.02)])
@pytest.mark.parametrize("energy", [0.0, 0.75, 100.0])
@pytest.mark.parametrize("food_present", [False, True])
def test_fast_settlement_matches_checked_public_methods(basal, cost, energy, food_present):
    settings = replace(
        DEFAULT_SETTINGS, initial_population=0, initial_food_count=0,
        updates_per_second=1, turn_rate=0,
        basal_metabolism_multiplier=basal / DEFAULT_SETTINGS.basal_metabolic_rate, movement_energy_cost=cost,
    )
    sim = Simulation(settings)
    organism = Organism(0, (100.0, 100.0), genome=Genome(radius=6), energy=energy)
    sim.population.organisms.append(organism)
    expected = replace(organism)
    if food_present:
        sim.environment.food.append(Food(0, (105.0, 100.0), 25.0))
        expected.gain_energy(25.0)
    sim.update()
    distance = math.dist(expected.position, organism.position)
    basal_spent = expected.apply_basal_metabolism(basal, 1)
    movement_spent = expected.apply_movement_expenditure(cost, distance)
    assert organism.energy == expected.energy
    assert sim.last_basal_expenditure == basal_spent
    assert sim.last_movement_expenditure == movement_spent
    assert not sim.environment.food


@pytest.mark.parametrize("invalid", [True, -1.0, math.nan, math.inf, "10", 10**400])
def test_invalid_reserve_rejected_before_fast_path(invalid):
    sim = Simulation(replace(DEFAULT_SETTINGS, initial_population=1,
                             initial_food_count=0))
    organism = sim.population.organisms[0]
    organism.energy = invalid
    position, heading = organism.position, organism.heading
    rng_state = sim.rng.getstate()
    with pytest.raises(ValueError):
        sim.update()
    assert sim.step_count == 0
    assert (organism.position, organism.heading) == (position, heading)
    assert sim.rng.getstate() == rng_state


@pytest.mark.parametrize("radius,food_radius", [(6, 3), (2.5, 1.5), (1, 8)])
@pytest.mark.parametrize("offset_kind", ["inside", "touch", "outside", "diagonal"])
def test_contact_prefilter_matches_exact_geometry(radius, food_radius, offset_kind):
    sim = Simulation(replace(DEFAULT_SETTINGS, initial_population=0,
                             initial_food_count=0))
    total_radius = radius + food_radius
    # Include exact tangency, one representable value on either side, and
    # small x with a non-contacting y coordinate (must still use full geometry).
    dx, dy = {
        "inside": (math.nextafter(total_radius, 0.0), 0.0),
        "touch": (total_radius, 0.0),
        "outside": (math.nextafter(total_radius, math.inf), 0.0),
        "diagonal": (0.5 * total_radius, total_radius),
    }[offset_kind]
    organism = Organism(0, (dx, dy), genome=Genome(radius=radius))
    food = Food(0, (0.0, 0.0), 25.0, radius=food_radius)
    sim.environment.food.append(food)
    touching = circles_touch(organism.position, radius, food.position, food_radius)
    assert sim.environment.resolve_food_consumption([organism]) == int(touching)
    assert organism.energy == (125.0 if touching else 100.0)


def test_density_experiments_share_initial_state():
    low = matched_scene(42, 100, 0.5, 0.02)
    high = matched_scene(42, 400, 0.5, 0.02)
    assert low.population.organisms == high.population.organisms
    assert low.rng.getstate() == high.rng.getstate()
    assert low.environment.food == high.environment.food[:100]
    assert len(low.environment.food) == low.settings.initial_food_count == 100
    assert len(high.environment.food) == high.settings.initial_food_count == 400
    assert summarize(low)["mean"] == 100.0
    assert summarize(low)["depleted"] == 0


def test_extinct_summary_and_balance():
    from scripts.calibrate_energy import check_balance, defined_median
    sim = Simulation(replace(DEFAULT_SETTINGS, initial_population=1,
                             initial_food_count=0, max_lifespan=0.01,
                             movement_speed=0, basal_metabolism_multiplier=0))
    sim.update()
    stats = summarize(sim)
    assert all(stats[k] is None for k in ('mean', 'median', 'minimum', 'maximum'))
    assert stats['active'] == stats['survival'] == 0
    assert stats['deaths'] == stats['old_age'] == 1
    assert stats['mortality'] == 100
    assert check_balance(sim, 100) == 0
    assert defined_median([None, 2, 4]) == 3
    assert defined_median([None]) is None
