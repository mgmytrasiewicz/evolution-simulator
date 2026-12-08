"""Verify physical contact and radius configuration."""

from dataclasses import replace

import pytest

from environment.food import Food
from simulation.geometry import circles_touch
from simulation.settings import DEFAULT_SETTINGS
from simulation.simulation import Simulation


@pytest.mark.parametrize(
    "position, expected",
    [
        ((10, 0), False),
        ((9, 0), True),
        ((8, 0), True),
        ((0, 0), True),
        ((0, -9), True),
        ((6, 8), False),
    ],
)
def test_contact(position, expected):
    assert circles_touch((0, 0), 6, position, 3) is expected
    assert circles_touch(position, 3, (0, 0), 6) is expected


def test_unequal_radii_diagonal_contact():
    assert circles_touch((10, 20), 2, (13, 24), 3)


def test_food_constructor_compatibility():
    assert Food(0, (0, 0), 25).radius == 3


def test_generated_food_radius():
    settings = replace(DEFAULT_SETTINGS, food_radius=7)
    simulation = Simulation(settings)

    assert all(
        item.radius == 7
        for item in simulation.environment.food
    )


@pytest.mark.parametrize(
    "name",
    ["food_radius", "organism_radius"],
)
@pytest.mark.parametrize(
    "radius",
    [0, -1, True, 2.5, float("inf"), float("nan")],
)
def test_invalid_radius(name, radius):
    with pytest.raises(ValueError):
        replace(DEFAULT_SETTINGS, **{name: radius})