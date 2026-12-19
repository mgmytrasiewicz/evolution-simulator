
"""Classify mortality without changing the active population."""

from dataclasses import dataclass
from enum import Enum

from organisms.organism import Organism


class DeathCause(Enum):
    """Supported causes of organism death."""

    STARVATION = "starvation"
    OLD_AGE = "old_age"


@dataclass(frozen=True)
class DeathRecord:
    """Snapshot of a death at a completed simulation step.

    Age and simulation_time are in seconds; energy_at_death is in EU.
    The simulation will construct records when mortality is integrated.
    """

    organism_id: int
    cause: DeathCause
    age: float
    energy_at_death: float
    step: int
    simulation_time: float


def classify_death(organism: Organism) -> DeathCause | None:
    """Return the death cause for valid organism state, without mutation.

    Call at the end-of-step mortality checkpoint once integrated.
    Starvation takes precedence over reaching the maximum lifespan.
    """
    if organism.energy == 0:
        return DeathCause.STARVATION
    if organism.age >= organism.max_lifespan:
        return DeathCause.OLD_AGE
    return None
