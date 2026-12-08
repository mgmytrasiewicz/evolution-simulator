"""Manage environmental resources."""

import math

from environment.food import Food
from organisms.organism import Organism
from simulation.geometry import circles_touch
from simulation.settings import Settings
from simulation.world import World


class Environment:
    """Own the food collection and generate its initial contents."""

    def __init__(self, world: World, settings: Settings) -> None:
        if settings.initial_food_count < 0:
            raise ValueError("Initial food count cannot be negative.")

        if not math.isfinite(settings.food_energy) or settings.food_energy <= 0:
            raise ValueError("Food energy must be positive and finite.")

        self.world = world
        self.food: list[Food] = []

        for food_id in range(settings.initial_food_count):
            self.food.append(
                Food(
                    food_id,
                    world.random_position(),
                    settings.food_energy,
                    radius=settings.food_radius,
                )
            )

    def consume_food(self, organism: Organism, food: Food) -> bool:
        """Transfer an available, touching food item to one organism.

        Return False for unavailable food or absent contact. If energy
        validation fails, propagate the exception without removing food.
        """
        for index, item in enumerate(self.food):
            if item is food:
                if not circles_touch(
                    organism.position,
                    organism.radius,
                    item.position,
                    item.radius,
                ):
                    return False

                organism.gain_energy(item.energy)
                del self.food[index]
                return True

        return False