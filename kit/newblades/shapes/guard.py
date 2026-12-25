"""Guards: a bar that follows a path, a flat disc, or a bar with a knuckle bow."""

import math
from dataclasses import dataclass

from ..mesh import Mesh
from .outline import around, circle

# One point on the path of a bar:
# (across the blade, towards the grip if negative or the tip if positive, half height, half thickness)
PathPoint = tuple[float, float, float, float]


def mirrored(half: list[PathPoint]) -> list[PathPoint]:
    """Completes a path that starts in the middle and is the same on both sides."""
    other_half = [(-across, *rest) for across, *rest in reversed(half[1:])]
    return other_half + half


@dataclass(frozen=True)
class BarGuard:
    surface: str
    path: list[PathPoint]
    turn_texture: bool = False  # for wood, where the grain runs along the surface
    texture_from_middle: bool = False  # the texture runs from the middle to both ends

    def add_to(self, mesh: Mesh, grip_length: float):
        self._add_bar(mesh, self.path)

    def _add_bar(self, mesh: Mesh, path: list[PathPoint]):
        travelled = [0]
        for a, b in zip(path, path[1:]):
            travelled.append(travelled[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))

        rings, texture = [], []
        for i, (across, forward, half_height, half_thickness) in enumerate(path):
            before, after = path[max(i - 1, 0)], path[min(i + 1, len(path) - 1)]
            step_across, step_forward = after[0] - before[0], after[1] - before[1]
            step = math.hypot(step_across, step_forward)
            # half the height of the bar, at a right angle to its direction
            up_across = -step_forward / step * half_height
            up_forward = step_across / step * half_height

            upper = (-(forward + up_forward), across + up_across)
            lower = (-(forward - up_forward), across - up_across)
            t = half_thickness
            rings.append([(*upper, t), (*lower, t), (*lower, -t), (*upper, -t)])

            along = travelled[i] / travelled[-1]
            if self.texture_from_middle:
                along = abs(2 * along - 1)
            ring_texture = [(along, 0), (along, 1), (along, 0), (along, 1), (along, 0)]
            if self.turn_texture:
                ring_texture = [(b, a) for a, b in ring_texture]
            texture.append(ring_texture)

        mesh.add_tube(self.surface, rings, texture)


@dataclass(frozen=True)
class KnuckleBowGuard(BarGuard):
    """A bar whose right end bends back to the pommel. Its length depends on the grip."""

    def add_to(self, mesh: Mesh, grip_length: float):
        bow = [
            (5.5, -grip_length * 0.35, 0.55, 0.75),
            (5.2, -grip_length * 0.72, 0.5, 0.75),
            (2.2, -grip_length - 0.9, 0.5, 0.7),
        ]
        self._add_bar(mesh, self.path + bow)


@dataclass(frozen=True)
class DiscGuard:
    surface: str
    half_width: float
    half_thickness: float
    half_height: float

    def add_to(self, mesh: Mesh, grip_length: float):
        corners = circle(10)
        rim = [(self.half_width * a, self.half_thickness * b) for a, b in corners]
        h = self.half_height

        def across(y):
            return 0.5 + 0.48 * y / self.half_width

        face_texture = [(across(y), 0.5 + 0.48 * z / self.half_thickness) for y, z in rim]
        for x, facing in ((-h, -1), (h, 1)):
            mesh.add_polygon(self.surface, [(x, y, z) for y, z in rim], face_texture, (facing, 0, 0))

        for i, j in around(len(rim)):
            (y1, z1), (y2, z2) = rim[i], rim[j]
            points = [(-h, y1, z1), (-h, y2, z2), (h, y2, z2), (h, y1, z1)]
            texture = [(across(y1), 0.1), (across(y2), 0.1), (across(y2), 0.5), (across(y1), 0.5)]
            mesh.add_polygon(self.surface, points, texture, (0, y1 + y2, z1 + z2))
