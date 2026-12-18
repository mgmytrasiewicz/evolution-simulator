
"""Manage the initial organism population."""

import math

from organisms.organism import Organism
from simulation.settings import Settings
from simulation.world import World


class Population:
    """Own the collection of organisms."""

    def __init__(
        self,
        world: World,
        settings: Settings,
    ) -> None:
        if settings.initial_population < 0:
            raise ValueError(
                "Initial population cannot be negative."
            )

        radius = settings.organism_radius

        if not isinstance(radius, int) or radius <= 0:
            raise ValueError(
                "Organism radius must be a positive integer."
            )

        self.world = world
        self.organisms: list[Organism] = []

        for organism_id in range(
            settings.initial_population
        ):
            self.organisms.append(
                Organism(
                    organism_id,
                    world.random_position(),
                    radius,
                    speed=settings.movement_speed,
                    vision_range=settings.vision_range,
                    heading=world.rng.uniform(
                        0.0,
                        math.tau,
                    ),
                    energy=settings.initial_organism_energy,
                    max_lifespan=settings.max_lifespan,
                    updates_per_second=settings.updates_per_second,
                )
            )