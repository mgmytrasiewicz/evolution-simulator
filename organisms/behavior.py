"""Rule-based movement independent of graphical rendering."""

import math
import random
from collections.abc import Sequence

from environment.food import Food
from organisms.organism import Organism
from simulation.world import World


def move_randomly(
    organism: Organism,
    world: World,
    rng: random.Random,
    turn_rate: float,
    delta_time: float,
) -> None:
    """Apply persistent movement, then clamp and reflect at boundaries."""
    if delta_time == 0:
        return

    heading = (organism.heading + rng.uniform(
        -turn_rate * delta_time, turn_rate * delta_time
    )) % math.tau

    x, y = organism.position

    dx = organism.speed * math.cos(heading) * delta_time
    dy = organism.speed * math.sin(heading) * delta_time

    x += dx
    y += dy

    if (x <= 0 and dx < 0) or (x >= world.width and dx > 0):
        heading = math.pi - heading

    if (y <= 0 and dy < 0) or (y >= world.height and dy > 0):
        heading = -heading

    organism.position = world.clamp_position((x, y))
    organism.heading = heading % math.tau

def find_nearest_food(
    organism: Organism,
    food_items: Sequence[Food],
) -> Food | None:
    """Return the nearest visible food, preferring the first on ties."""
    x, y = organism.position
    vision_squared = organism.vision_range ** 2
    nearest_food: Food | None = None
    nearest_distance_squared = math.inf

    for food in food_items:
        food_x, food_y = food.position
        dx = food_x - x
        dy = food_y - y
        distance_squared = dx * dx + dy * dy

        if (
            distance_squared <= vision_squared
            and distance_squared < nearest_distance_squared
        ):
            nearest_food = food
            nearest_distance_squared = distance_squared

    return nearest_food