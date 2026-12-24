
"""Verify configuration of organism energy expenditure."""

from dataclasses import replace

import pytest

from simulation.settings import DEFAULT_SETTINGS, Settings


@pytest.mark.parametrize(
    "name, expected",
    [("basal_metabolic_rate", 0.5), ("movement_energy_cost", 0.02), ("basal_metabolism_multiplier", 1.0)],
)
def test_default_metabolism_setting(name, expected):
    assert getattr(Settings(), name) == expected
    assert getattr(DEFAULT_SETTINGS, name) == expected


@pytest.mark.parametrize("name", ["movement_energy_cost", "basal_metabolism_multiplier"])
@pytest.mark.parametrize("value", [0, 0.0, 1, 0.125, 10.0])
def test_valid_metabolism_setting(name, value):
    settings = replace(DEFAULT_SETTINGS, **{name: value})
    assert getattr(settings, name) == value


@pytest.mark.parametrize("name", ["basal_metabolic_rate", "movement_energy_cost", "basal_metabolism_multiplier"])
@pytest.mark.parametrize(
    "value",
    [-1, -0.01, True, False, float("nan"), float("inf"),
     float("-inf"), "0.5", None, 10**400],
)
def test_invalid_metabolism_setting(name, value):
    with pytest.raises(ValueError, match=name):
        replace(DEFAULT_SETTINGS, **{name: value})


def test_both_metabolism_costs_can_be_disabled():
    settings = replace(
        DEFAULT_SETTINGS, basal_metabolism_multiplier=0.0, movement_energy_cost=0.0
    )
    assert settings.basal_metabolism_multiplier == settings.movement_energy_cost == 0.0
    assert settings.basal_metabolic_rate == 0.5


@pytest.mark.parametrize("value", [0.1, 0.125, 1, 2.0])
def test_valid_genetic_basal_rate(value):
    assert Settings(basal_metabolic_rate=value).basal_metabolic_rate == value


@pytest.mark.parametrize("value", [0, 0.0, 10.0])
def test_out_of_bounds_genetic_basal_rate(value):
    with pytest.raises(ValueError, match="basal_metabolic_rate"):
        Settings(basal_metabolic_rate=value)
