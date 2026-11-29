"""Rule-based movement independent of graphical rendering."""

import math
import random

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