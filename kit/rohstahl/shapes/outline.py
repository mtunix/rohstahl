"""Points on a circle, used by all round parts."""

import math


def circle(corners: int, half_step: bool = False) -> list[tuple[float, float]]:
    """Corners of a regular polygon with radius 1. `half_step` turns it so that a flat side is on top."""
    turn = 0.5 if half_step else 0
    angles = [2 * math.pi * (i + turn) / corners for i in range(corners)]
    return [(math.cos(angle), math.sin(angle)) for angle in angles]


def around(corners: int) -> list[tuple[int, int]]:
    """Pairs of neighbouring corners, once all the way round."""
    return [(i, (i + 1) % corners) for i in range(corners)]
