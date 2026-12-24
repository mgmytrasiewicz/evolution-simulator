"""Verify consistent initial genetic configuration at construction."""

import pytest

from organisms.genome import Genome
from simulation.settings import Settings
from simulation.simulation import Simulation


CASES = [
    ("movement_speed", "speed", 0, 120),
    ("vision_range", "vision_range", 0, 300),
    ("organism_radius", "radius", 1, 20),
    ("basal_metabolic_rate", "basal_metabolic_rate", 0.1, 2),
    ("reproduction_threshold", "reproduction_threshold", 50, 500),
]


@pytest.mark.parametrize("field,gene,lower,upper", CASES)
@pytest.mark.parametrize("population", [0, 1])
def test_boundaries(field, gene, lower, upper, population):
    for value in (lower, upper):
        settings = Settings(initial_population=population, **{field: value})
        genome = Genome.from_settings(settings)
        assert getattr(genome, gene) == value
        simulation = Simulation(settings)
        assert len(simulation.population.organisms) == population
        assert all(o.genome == genome for o in simulation.population.organisms)


@pytest.mark.parametrize("field,gene,lower,upper", CASES)
@pytest.mark.parametrize("population", [0, 1])
def test_invalid_bounds(field, gene, lower, upper, population):
    offset = 1 if field == "organism_radius" else 0.01
    for value in (lower - offset, upper + offset):
        with pytest.raises(ValueError):
            Settings(initial_population=population, **{field: value})


@pytest.mark.parametrize("field,gene,lower,upper", CASES)
@pytest.mark.parametrize("value", [True, False, float("nan"), float("inf"),
                                   -float("inf"), "1", None, [], 10**400])
def test_invalid_types_and_nonfinite(field, gene, lower, upper, value):
    with pytest.raises(ValueError):
        Settings(**{field: value})


def test_fractional_radius_only_allowed_in_genome():
    with pytest.raises(ValueError, match="organism_radius"):
        Settings(organism_radius=6.5)
    assert Genome(radius=6.5).radius == 6.5
