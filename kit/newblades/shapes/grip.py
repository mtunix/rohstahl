"""Grips: a six-sided handle with one or two wrappings, and a metal ring between them."""

from dataclasses import dataclass

from ..mesh import Mesh
from .outline import circle

GRIP_LENGTHS = {"one-hand": 14.6, "hand-and-a-half": 19.5, "two-hand": 26.5}

START = 0.9  # the grip begins just behind the guard
CORNERS = 6

# (position from the guard = 0 to the pommel = 1, half width, half thickness)
PROFILES = {
    "straight": [(0, 1.45, 1.1), (0.5, 1.7, 1.3), (1, 1.35, 1.05)],
    "bottle": [(0, 1.7, 1.3), (0.35, 1.55, 1.2), (1, 1.15, 0.95)],
    "waisted": [(0, 1.65, 1.25), (0.3, 1.4, 1.1), (0.7, 1.6, 1.25), (1, 1.3, 1.05)],
    "stick": [(0, 1.5, 1.35), (1, 1.4, 1.25)],
}


@dataclass(frozen=True)
class Grip:
    surface: str
    profile: str
    second_surface: str | None = None  # a different wrapping on the half next to the pommel
    ring_surface: str | None = None  # the ring appears wherever two wrappings meet
    one_piece: bool = False  # stays in one piece on two-handers, for wooden handles

    def add_to(self, mesh: Mesh, length_name: str):
        length = GRIP_LENGTHS[length_name]
        two_handed = length_name == "two-hand"
        scale = 1.06 if two_handed else 1
        pieces = 2 if self.second_surface or (two_handed and not self.one_piece) else 1
        # On shorter grips two different wrappings share one length of texture, so the pattern keeps its size.
        share_texture = self.second_surface and not two_handed

        def ring_at(x, position, size=1.0):
            half_width, half_thickness = self._size_at(position)
            width, thickness = size * scale * half_width, size * scale * half_thickness
            return [(x, width * a, thickness * b) for a, b in circle(CORNERS)]

        def x_at(position):
            return START + (length - START) * position

        for piece in range(pieces):
            start, end = piece / pieces, (piece + 1) / pieces
            inner = {position for position, *_ in PROFILES[self.profile] if start < position < end}
            positions = sorted({start, end} | inner)

            rings = [ring_at(x_at(position), position) for position in positions]
            texture = []
            for position in positions:
                along = position if share_texture else position * pieces - piece
                # there and back again, so that no seam shows
                texture.append([(abs((i / 3 + 1) % 2 - 1), along) for i in range(CORNERS + 1)])
            surface = self.second_surface if self.second_surface and piece else self.surface
            mesh.add_tube(surface, rings, texture, close_start=False, close_end=False)

        if pieces == 2 and self.ring_surface:
            middle = x_at(0.5)
            rings = [ring_at(middle - 0.7, 0.5), ring_at(middle, 0.5, 1.28), ring_at(middle + 0.7, 0.5)]
            texture = [[(i / CORNERS, along) for i in range(CORNERS + 1)] for along in (0, 0.5, 1)]
            mesh.add_tube(self.ring_surface, rings, texture, close_start=False, close_end=False)

    def _size_at(self, position: float) -> tuple[float, float]:
        """Half width and half thickness at a position between 0 and 1."""
        profile = PROFILES[self.profile]
        for (start, width1, thickness1), (end, width2, thickness2) in zip(profile, profile[1:]):
            if position <= end + 1e-9:
                share = (position - start) / (end - start)
                return width1 + (width2 - width1) * share, thickness1 + (thickness2 - thickness1) * share
        raise ValueError(f"position {position} is outside the grip")
