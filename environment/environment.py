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


    def resolve_food_consumption(
        self,
        organisms: list[Organism],
    ) -> int:
        """Allocate touching food by distance, breaking near ties randomly.

        IDs must be unique within each collection. Positions remain fixed
        during this single-threaded operation. Return the number consumed.
        """
        ordered = sorted(
            organisms,
            key=lambda organism: organism.organism_id,
        )
        # Cache inherited radii and fixed positions for this operation only.
        organism_data = [
            (organism, organism.radius, organism.position, organism.position[0])
            for organism in ordered
        ]
        consumed = 0

        for food in sorted(
            self.food,
            key=lambda item: item.food_id,
        ):
            candidates = []
            food_position = food.position
            food_x = food_position[0]
            food_radius = food.radius

            for (
                organism, organism_radius, organism_position, organism_x
            ) in organism_data:
                # Reject impossible contact using the same squared-distance
                # arithmetic as circles_touch; keep exact contact authoritative.
                dx = organism_x - food_x
                radius = organism_radius + food_radius
                if dx * dx > radius * radius:
                    continue
                if circles_touch(
                    organism_position,
                    organism_radius,
                    food_position,
                    food_radius,
                ):
                    distance = math.dist(
                        organism_position,
                        food_position,
                    )
                    candidates.append((distance, organism))

            if not candidates:
                continue

            minimum = min(
                distance for distance, _ in candidates
            )

            closest = [
                organism
                for distance, organism in candidates
                if math.isclose(
                    distance,
                    minimum,
                    rel_tol=0.0,
                    abs_tol=1e-9,
                )
            ]

            winner = (
                closest[0]
                if len(closest) == 1
                else self.world.rng.choice(closest)
            )

            if self.consume_food(winner, food):
                consumed += 1

        return consumed
