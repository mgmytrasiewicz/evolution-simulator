"""Verify configuration and initialization of organism vision."""

from dataclasses import replace

import pytest

from organisms.genome import Genome
from organisms.organism import Organism
from simulation.settings import DEFAULT_SETTINGS
from simulation.simulation import Simulation


def test_default_vision_range():
    assert DEFAULT_SETTINGS.vision_range == 100.0
    assert Organism(0, (0, 0), genome=Genome(radius=6)).vision_range == 100.0


@pytest.mark.parametrize(
    "vision_range",
    [0.0, 75.0, 150.0],
)
def test_population_vision_range(vision_range):
    settings = replace(
        DEFAULT_SETTINGS,
        vision_range=vision_range,
    )

    simulation = Simulation(settings)

    assert all(
        organism.vision_range == vision_range
        for organism in simulation.population.organisms
    )


@pytest.mark.parametrize(
    "value",
    [-1, float("inf"), float("nan"), True, "far"],
)
def test_invalid_vision_range(value):
    with pytest.raises(ValueError):
        replace(DEFAULT_SETTINGS, vision_range=value)