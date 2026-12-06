"""Geometry calculations independent of rendering."""


def circles_touch(
    position_a: tuple[float, float],
    radius_a: float,
    position_b: tuple[float, float],
    radius_b: float,
) -> bool:
    """Return whether two circles touch or overlap (valid radii assumed)."""
    ax, ay = position_a
    bx, by = position_b

    dx = ax - bx
    dy = ay - by

    combined_radius = radius_a + radius_b

    return dx * dx + dy * dy <= combined_radius * combined_radius