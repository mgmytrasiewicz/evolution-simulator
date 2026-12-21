"""Verify genome construction, validation and immutability."""

from dataclasses import FrozenInstanceError, replace

import pytest

from organisms.genome import Genome
from simulation.settings import Settings


BOUNDS = [
    ("speed", 0.0, 120.0),
    ("vision_range", 0.0, 300.0),
    ("radius", 1.0, 20.0),
    ("basal_metabolic_rate", 0.1, 2.0),
    ("reproduction_threshold", 50.0, 500.0),
]


def test_defaults():
    assert Genome() == Genome(40.0, 100.0, 6.0, 0.5, 150.0)
    assert Genome.from_settings() == Genome()


def test_custom_settings():
    settings = Settings(movement_speed=55, vision_range=80,
                        organism_radius=8, basal_metabolic_rate=0.8,
                        reproduction_threshold=180)
    assert Genome.from_settings(settings) == Genome(55, 80, 8, 0.8, 180)


@pytest.mark.parametrize("name,lower,upper", BOUNDS)
def test_boundaries(name, lower, upper):
    for value in (lower, upper):
        assert getattr(Genome(**{name: value}), name) == value


@pytest.mark.parametrize("name,lower,upper", BOUNDS)
def test_outside_boundaries(name, lower, upper):
    for value in (lower - 0.01, upper + 0.01):
        with pytest.raises(ValueError, match=name):
            Genome(**{name: value})


@pytest.mark.parametrize("name", [item[0] for item in BOUNDS])
@pytest.mark.parametrize("value", [float("nan"), float("inf"), -float("inf"),
                                   True, False, "40", None, [], 10**400])
def test_invalid_values(name, value):
    with pytest.raises(ValueError, match=name):
        Genome(**{name: value})


def test_immutable():
    genome = Genome()
    with pytest.raises(FrozenInstanceError):
        genome.speed = 50


def test_modified_copy():
    parent = Genome()
    child = replace(parent, speed=42)
    assert parent.speed == 40
    assert child == Genome(speed=42)
    assert child != parent
    with pytest.raises(ValueError):
        replace(parent, speed=121)


def test_legacy_settings_are_validated_at_genome_conversion():
    settings = Settings(movement_speed=121)
    with pytest.raises(ValueError, match="speed"):
        Genome.from_settings(settings)


@pytest.mark.parametrize("value", [49, 501, True, float("nan")])
def test_invalid_reproduction_setting(value):
    with pytest.raises(ValueError, match="reproduction_threshold"):
        Settings(reproduction_threshold=value)
