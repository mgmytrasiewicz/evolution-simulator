"""Rule-based movement independent of graphical rendering."""

import math
import random
from collections.abc import Sequence

from environment.food import Food
from organisms.organism import Organism
from simulation.world import World


def _validate_distance_limit(limit: float) -> None:
    """Accept nonnegative distances, including infinity for no limit."""
    if isinstance(limit, bool) or not isinstance(limit, (int, float)):
        raise ValueError("max_distance must be nonnegative.")

    try:
        valid = not math.isnan(limit) and limit >= 0
    except OverflowError:
        valid = False

    if not valid:
        raise ValueError("max_distance must be nonnegative.")

def move_randomly(
    organism: Organism,
    world: World,
    rng: random.Random,
    turn_rate: float,
    delta_time: float,
    max_distance: float = math.inf,
) -> None:
    """Apply persistent movement, then clamp and reflect at boundaries."""
    _validate_distance_limit(max_distance)
    
    if delta_time == 0:
        return

    heading = (organism.heading + rng.uniform(
        -turn_rate * delta_time, turn_rate * delta_time
    )) % math.tau

    x, y = organism.position

    if max_distance == 0:
        organism.heading = heading
        return

    if organism.speed * delta_time > max_distance:
        dx = max_distance * math.cos(heading)
        dy = max_distance * math.sin(heading)
    else:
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

def move_towards_food(
    organism: Organism,
    food: Food,
    world: World,
    delta_time: float,
    *,
    max_distance: float = math.inf,
) -> None:
    """Move directly towards food without passing its position."""
    _validate_distance_limit(max_distance)

    if (
        delta_time == 0
        or organism.speed == 0
        or max_distance == 0
    ):
        return

    x, y = organism.position
    food_x, food_y = food.position
    dx = food_x - x
    dy = food_y - y
    distance = math.hypot(dx, dy)

    if distance == 0:
        return

    organism.heading = math.atan2(dy, dx) % math.tau

    movement_distance = min(
        organism.speed * delta_time,
        distance,
        max_distance,
    )

    if movement_distance == distance:
        new_position = food.position
    else:
        new_position = (
            x + (dx / distance) * movement_distance,
            y + (dy / distance) * movement_distance,
        )

    organism.position = world.clamp_position(new_position)
