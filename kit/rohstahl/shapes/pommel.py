"""Pommels in five shapes. Each one starts where the grip ends."""

import math
from dataclasses import dataclass

from ..mesh import Mesh
from .outline import around, circle

OVERLAP = 0.25  # how far a pommel reaches into the grip
DEEPEST_RIM = 1.6  # cm of the front that a folded rim shows at most


@dataclass(frozen=True)
class TurnedPommel:
    """Round, as if made on a lathe: caps, knobs, balls and spikes."""

    surface: str
    profile: list[tuple[float, float, float]]  # (distance, half width, half thickness)
    corners: int = 6

    def add_to(self, mesh: Mesh, grip_length: float):
        start = grip_length - OVERLAP
        length = self.profile[-1][0]
        rings, texture = [], []
        for distance, half_width, half_thickness in self.profile:
            rings.append(
                [(start + distance, half_width * a, half_thickness * b) for a, b in circle(self.corners, True)]
            )
            along = 0.1 + 0.8 * distance / length
            texture.append(
                [(0.3 + 0.4 * abs((2 * i / self.corners) % 2 - 1), along) for i in range(self.corners + 1)]
            )
        ends_in_point = self.profile[-1][1] <= 0.1
        mesh.add_tube(self.surface, rings, texture, close_end=not ends_in_point)


@dataclass(frozen=True)
class WheelPommel:
    """A disc seen from the side, thicker in the middle."""

    surface: str
    radius: float
    half_rim: float  # half the thickness at the rim and in the middle
    half_middle: float
    corners: int = 8

    def add_to(self, mesh: Mesh, grip_length: float):
        centre = grip_length - OVERLAP + self.radius - 0.5
        corners = circle(self.corners, True)

        def point(corner, z):
            return centre + self.radius * corner[0], self.radius * corner[1], z

        def on_disc(corner, radius):
            return 0.5 + radius * corner[0], 0.5 + radius * corner[1]

        for i, j in around(self.corners):
            a, b = corners[i], corners[j]
            rim_a, rim_b = on_disc(a, 0.46), on_disc(b, 0.46)
            for side in (1, -1):
                z = side * self.half_rim
                points = [(centre, 0, side * self.half_middle), point(a, z), point(b, z)]
                mesh.add_polygon(self.surface, points, [(0.5, 0.5), rim_a, rim_b], (0, 0, side))
            z = self.half_rim
            points = [point(a, z), point(b, z), point(b, -z), point(a, -z)]
            texture = [rim_a, rim_b, on_disc(b, 0.37), on_disc(a, 0.37)]
            mesh.add_polygon(self.surface, points, texture, (a[0] + b[0], a[1] + b[1], 0))


@dataclass(frozen=True)
class RingPommel:
    surface: str
    outer_radius: float
    inner_radius: float
    half_thickness: float

    def add_to(self, mesh: Mesh, grip_length: float):
        corner_count = 8
        centre = grip_length - OVERLAP + self.outer_radius - 0.3
        corners = circle(corner_count, True)
        outer, inner, t = self.outer_radius, self.inner_radius, self.half_thickness

        def point(corner, radius, z):
            return centre + radius * corner[0], radius * corner[1], z

        for i, j in around(corner_count):
            a, b = corners[i], corners[j]
            u, w = i / corner_count, (i + 1) / corner_count
            outwards = (a[0] + b[0], a[1] + b[1], 0)
            inwards = (-outwards[0], -outwards[1], 0)

            for side in (1, -1):
                z = side * t
                points = [point(a, inner, z), point(b, inner, z), point(b, outer, z), point(a, outer, z)]
                mesh.add_polygon(self.surface, points, [(u, 0.8), (w, 0.8), (w, 0.2), (u, 0.2)], (0, 0, side))
            for radius, facing in ((outer, outwards), (inner, inwards)):
                points = [point(a, radius, t), point(b, radius, t), point(b, radius, -t), point(a, radius, -t)]
                mesh.add_polygon(self.surface, points, [(u, 0.3), (w, 0.3), (w, 0.7), (u, 0.7)], facing)


@dataclass(frozen=True)
class PlatePommel:
    """A flat plate cut out along an outline."""

    surface: str
    outline: list[tuple[float, float]]  # (distance, across)
    half_thickness: float = 1.0
    texture: list[tuple[float, float]] | None = None  # one per point; worked out from the outline if missing
    folded_rim: bool = False  # the picture on the front goes on around the rim, instead of being stretched over it

    def add_to(self, mesh: Mesh, grip_length: float):
        start = grip_length - OVERLAP
        texture = self.texture or self._texture_from_outline()
        if self.folded_rim:
            side_texture = self._fold_over_rim(texture)
        else:
            side_texture = [(across * 0.9 + 0.05, along * 0.8 + 0.1) for across, along in texture]

        def points_at(z):
            return [(start + distance, across, z) for distance, across in self.outline]

        front, back = points_at(self.half_thickness), points_at(-self.half_thickness)
        mesh.add_polygon(self.surface, front, texture, (0, 0, 1))
        mesh.add_polygon(self.surface, back, texture, (0, 0, -1))
        for i, j in around(len(self.outline)):
            (distance1, across1), (distance2, across2) = self.outline[i], self.outline[j]
            mesh.add_polygon(
                self.surface,
                [front[i], front[j], back[j], back[i]],
                [texture[i], texture[j], side_texture[j], side_texture[i]],
                (distance1 + distance2 - 3.0, across1 + across2, 0),
            )

    def _fold_over_rim(self, texture):
        """Where the back edge of the rim is on the picture: as far inside the front as the plate is thick."""
        distances, acrosses = zip(*self.outline)
        texture_across, texture_along = zip(*texture)
        depth = min(2 * self.half_thickness, DEEPEST_RIM)
        scale_across = depth * _span(texture_across) / _span(acrosses)
        scale_along = depth * _span(texture_along) / _span(distances)

        folded = []
        for i, (across, along) in enumerate(texture):
            # From the line between the two neighbours at right angles into the plate, so that the pieces
            # of the rim meet without a seam. The outlines run from -across to +across at the grip.
            before, after = self.outline[i - 1], self.outline[(i + 1) % len(self.outline)]
            length = math.dist(before, after)
            inwards_along = (after[1] - before[1]) / length
            inwards_across = (before[0] - after[0]) / length
            folded.append((_limit(across + inwards_across * scale_across), _limit(along + inwards_along * scale_along)))
        return folded

    def _texture_from_outline(self):
        width = max(abs(across) for _, across in self.outline)
        length = max(distance for distance, _ in self.outline)
        return [
            (0.5 + across / (2.1 * width), 0.08 + 0.84 * distance / length) for distance, across in self.outline
        ]


@dataclass(frozen=True)
class FishtailPommel:
    """Four-sided and widening towards the end."""

    surface: str
    profile: list[tuple[float, float, float]]  # (distance, half width, half thickness)

    def add_to(self, mesh: Mesh, grip_length: float):
        start = grip_length - OVERLAP
        length = self.profile[-1][0]
        rings, texture = [], []
        for distance, w, t in self.profile:
            x, along = start + distance, distance / length
            rings.append([(x, w, t), (x, -w, t), (x, -w, -t), (x, w, -t)])
            texture.append([(0.35 if i % 2 == 0 else 0.65, along) for i in range(5)])
        mesh.add_tube(self.surface, rings, texture)


def _span(values):
    return max(values) - min(values)


def _limit(value):
    return min(max(value, 0.0), 1.0)
