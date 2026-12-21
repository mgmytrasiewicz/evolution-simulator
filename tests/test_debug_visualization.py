"""Verify the optional overlay using Pygame's dummy video driver."""
from dataclasses import replace

import pytest

pygame = pytest.importorskip("pygame")

from environment.food import Food
from organisms.organism import Organism
from simulation.settings import DEFAULT_SETTINGS
from simulation.simulation import Simulation
from visualization.renderer import Renderer


@pytest.fixture
def scene(monkeypatch):
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    pygame.display.init()
    pygame.font.init()
    try:
        settings = replace(DEFAULT_SETTINGS, initial_population=1,
                           initial_food_count=0)
        sim = Simulation(settings)
        sim.population.organisms[0].position = (200, 200)
        sim.environment.food.append(Food(0, (250, 200), 10))
        yield sim, Renderer(settings)
    finally:
        pygame.quit()


def test_toggle(scene):
    _, renderer = scene
    assert not renderer.debug_enabled
    renderer.toggle_debug()
    assert renderer.debug_enabled
    renderer.toggle_debug()
    assert not renderer.debug_enabled


def test_overlay_pixels(scene):
    sim, renderer = scene
    food, organisms = sim.environment.food, sim.population.organisms
    renderer.render(food, organisms)
    assert renderer.screen.get_at((225, 200))[:3] == sim.settings.background_color
    renderer.toggle_debug()
    renderer.render(food, organisms)
    assert renderer.screen.get_at((225, 200))[:3] == (251, 191, 36)
    renderer.toggle_debug()
    renderer.render(food, organisms)
    assert renderer.screen.get_at((225, 200))[:3] == sim.settings.background_color


def test_render_does_not_change_simulation(scene):
    sim, renderer = scene
    reference = Simulation(sim.settings)
    reference.population.organisms[0].position = (200, 200)
    reference.environment.food.extend(sim.environment.food)
    for _ in range(10):
        renderer.toggle_debug()
        renderer.render(sim.environment.food, sim.population.organisms)
        sim.update()
        reference.update()
        assert sim.population.organisms == reference.population.organisms
        assert sim.environment.food == reference.environment.food
        assert sim.rng.getstate() == reference.rng.getstate()
        assert sim.step_count == reference.step_count


def test_render_uses_entity_radii(scene):
    sim, renderer = scene

    organism = sim.population.organisms[0]
    sim.population.organisms[0] = Organism(
        organism.organism_id, organism.position,
        genome=replace(organism.genome, radius=12),
        heading=organism.heading, energy=organism.energy,
        max_lifespan=organism.max_lifespan,
        updates_per_second=organism.updates_per_second,
    )

    sim.environment.food[:] = [
        Food(0, (250, 200), 10, radius=8)
    ]

    renderer.render(
        sim.environment.food,
        sim.population.organisms,
    )

    assert (
        renderer.screen.get_at((209, 200))[:3]
        == sim.settings.organism_color
    )

    assert (
        renderer.screen.get_at((256, 200))[:3]
        == sim.settings.food_color
    )
