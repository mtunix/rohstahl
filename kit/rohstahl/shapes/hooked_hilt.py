"""Hilts carved from one piece, with an end that hooks around the hand.

A hilt has its own picture, painted on exactly this outline and seen from the side. It is cut into a grip and
a pommel, so that both also fit all other parts.
"""

from dataclasses import dataclass

from ..mesh import Mesh, Point, TexturePoint
from .grip import GRIP_LENGTHS

# From the guard to the hook: half thickness, and where the row meets the back and the edge side.
# Positions are (distance from the guard, across) in cm. The hook points to the side of the cutting edge.
STATIONS = [
    (1.15, (0.5, -1.45), (0.5, 1.45)),
    (1.2, (4.0, -1.4), (4.0, 1.5)),
    (1.35, (8.0, -1.7), (8.0, 1.8)),
    (1.2, (12.0, -1.45), (11.8, 1.45)),
    (1.15, (14.6, -1.5), (14.6, 2.0)),
    (1.2, (17.0, -1.0), (15.4, 2.6)),
    (1.05, (18.6, 0.9), (16.6, 3.7)),
    (0.8, (18.9, 2.6), (17.7, 4.1)),
]
JOINT = 4  # number of the station where the pommel begins
START, END = STATIONS[0][1][0], STATIONS[JOINT][1][0]

ACROSS = (0, 0.24, 0.76, 1)  # the corners of a row, from the back to the edge side
RIM = 0.42  # thickness at both sides, compared with the middle
RECESS = 0.05  # cm that the closed front of a pommel lies inside, so that it does not touch the end of the grip
RIM_DEPTH = 0.22  # the narrow sides show this much of the picture next to them

# The part of the hilt that the picture shows, in cm: a little more than the outline.
MARGIN = 0.15
_corners = [corner for _, *both_sides in STATIONS for corner in both_sides]
NEAREST, FARTHEST = min(x for x, _ in _corners) - MARGIN, max(x for x, _ in _corners) + MARGIN
LOWEST, HIGHEST = min(y for _, y in _corners) - MARGIN, max(y for _, y in _corners) + MARGIN


@dataclass(frozen=True)
class HookedGrip:
    surface: str

    def add_to(self, mesh: Mesh, length_name: str):
        """Longer grips are stretched. That of a two-hander is set together from two."""
        pieces = 2 if length_name == "two-hand" else 1
        piece_length = (GRIP_LENGTHS[length_name] - START) / pieces
        for piece in range(pieces):

            def move(x, before=piece * piece_length):
                return START + before + (x - START) / (END - START) * piece_length

            rows = STATIONS[: JOINT + 1]
            is_last = piece == pieces - 1
            if not is_last:  # ends as wide as the next piece begins
                thickness, (_, back), (_, edge_side) = STATIONS[0]
                rows = [*rows[:-1], (thickness, (END, back), (END, edge_side))]
            _add_rows(mesh, self.surface, rows, move, close_start=False, close_end=is_last)


@dataclass(frozen=True)
class HookedPommel:
    surface: str

    def add_to(self, mesh: Mesh, grip_length: float):
        _add_rows(mesh, self.surface, STATIONS[JOINT:], lambda x: x - END + grip_length)


def _add_rows(mesh: Mesh, surface: str, stations: list, move, close_start: bool = True, close_end: bool = True):
    """A skin over all rows. The first one is next to the guard."""
    rows = [_Row(*station) for station in stations]
    last = len(ACROSS) - 1

    def add(corners: list[tuple[Point, TexturePoint]], facing: Point, shift: float = 0):
        points = [(move(x) + shift, y, z) for (x, y, z), _ in corners]
        mesh.add_polygon(surface, points, [place for _, place in corners], facing)

    for row, following in zip(rows, rows[1:]):
        for i in range(last):
            for side in (1, -1):
                corners = [row.corner(i, side), row.corner(i + 1, side)]
                add([*corners, following.corner(i + 1, side), following.corner(i, side)], (0, 0, side))
        for i, inwards in ((0, RIM_DEPTH), (last, -RIM_DEPTH)):
            corners = [row.corner(i, 1), following.corner(i, 1)]
            corners += [following.corner(i, -1, across=inwards), row.corner(i, -1, across=inwards)]
            add(corners, (0, -inwards, 0))

    ends = [(rows[0], rows[1], RECESS)] if close_start else []
    ends += [(rows[-1], rows[-2], 0)] if close_end else []
    for end, neighbour, shift in ends:
        facing = [a - b for a, b in zip(end.middle, neighbour.middle)]
        for i in range(last):
            corners = [end.corner(i, 1), end.corner(i + 1, 1)]
            corners += [end.corner(i + 1, -1, towards=neighbour), end.corner(i, -1, towards=neighbour)]
            add(corners, (*facing, 0), shift)


@dataclass(frozen=True)
class _Row:
    half_thickness: float
    back: tuple[float, float]
    edge_side: tuple[float, float]

    @property
    def middle(self) -> tuple[float, float]:
        return self.at(0.5)

    def at(self, share: float) -> tuple[float, float]:
        return tuple(a + (b - a) * share for a, b in zip(self.back, self.edge_side))

    def corner(self, number: int, side: int, across: float = 0, towards=None) -> tuple[Point, TexturePoint]:
        """A corner on the front (side 1) or back (-1), and its place in the picture.

        The place can be moved `across` the row or `towards` another one.
        """
        x, y = self.at(ACROSS[number])
        z = side * self.half_thickness * (RIM if number in (0, len(ACROSS) - 1) else 1)
        shown_x, shown_y = self.at(ACROSS[number] + across)
        if towards:
            next_x, next_y = towards.at(ACROSS[number])
            shown_x, shown_y = (shown_x + next_x) / 2, (shown_y + next_y) / 2
        return (x, y, z), _in_picture(shown_x, shown_y)


def _in_picture(x: float, y: float) -> TexturePoint:
    """The hilt lies on its side in the picture, with the hook on the left."""
    return (y - LOWEST) / (HIGHEST - LOWEST), (FARTHEST - x) / (FARTHEST - NEAREST)
