"""A simple triangle mesh with texture coordinates."""

from dataclasses import dataclass

from .textures import SURFACES

Point = tuple[float, float, float]
TexturePoint = tuple[float, float]  # position on a surface: (across, along), each from 0 to 1


@dataclass(frozen=True)
class Triangle:
    points: list[Point]
    surface: str
    on_surface: list[TexturePoint]  # one position on the surface per point

    @property
    def sheet(self) -> str:
        return SURFACES[self.surface].sheet

    @property
    def texture_points(self) -> list[TexturePoint]:
        """Positions on the whole texture sheet."""
        return [SURFACES[self.surface].on_sheet(across, along) for across, along in self.on_surface]


@dataclass(frozen=True)
class PaintedTriangle:
    """Like `Triangle`, but with positions on the whole sheet instead of on a named surface."""

    points: list[Point]
    sheet: str
    texture_points: list[TexturePoint]


class Mesh:
    def __init__(self):
        self.triangles: list[Triangle | PaintedTriangle] = []

    @property
    def length(self) -> float:
        """Length along the sword in cm."""
        xs = [point[0] for triangle in self.triangles for point in triangle.points]
        return max(xs) - min(xs)

    def add_painted(self, shape: dict, start: float = 0, stretch: Point = (1, 1, 1)):
        """Adds a finished shape from builder/forged/parts.json, `start` cm further along the sword."""
        corners, own = shape["corners"], shape["own"]
        points = [
            tuple(value * scale for value, scale in zip(corners[i : i + 3], stretch))
            for i in range(0, len(corners), 5)
        ]
        on_sheet = list(zip(own["texture"][::2], own["texture"][1::2]))
        for i in range(0, len(shape["faces"]), 3):
            face = shape["faces"][i : i + 3]
            moved = [(points[n][0] + start, *points[n][1:]) for n in face]
            self.triangles.append(PaintedTriangle(moved, own["sheet"], [on_sheet[n] for n in face]))

    def add_polygon(self, surface: str, points: list[Point], texture: list[TexturePoint], facing: Point):
        """Adds a flat polygon. `facing` is any direction on the side it should be visible from."""
        for i in range(1, len(points) - 1):
            corners = [points[0], points[i], points[i + 1]]
            corner_texture = [texture[0], texture[i], texture[i + 1]]
            normal = _cross(_subtract(corners[1], corners[0]), _subtract(corners[2], corners[0]))
            if _dot(normal, normal) < 1e-9:
                continue  # no area
            if _dot(normal, facing) < 0:
                corners.reverse()
                corner_texture.reverse()
            self.triangles.append(Triangle(corners, surface, corner_texture))

    def add_tube(
        self,
        surface: str,
        rings: list[list[Point]],
        texture: list[list[TexturePoint]],
        close_start: bool = True,
        close_end: bool = True,
    ):
        """Adds a skin over rings of points.

        Each ring of `texture` has one entry more than the ring of points: the first corner
        again, so that the texture can run all the way round.
        """
        corner_count = len(rings[0])
        centres = [_centre(ring) for ring in rings]

        for k in range(len(rings) - 1):
            middle = [(a + b) / 2 for a, b in zip(centres[k], centres[k + 1])]
            for i in range(corner_count):
                j = (i + 1) % corner_count
                points = [rings[k][i], rings[k][j], rings[k + 1][j], rings[k + 1][i]]
                corner_texture = [texture[k][i], texture[k][i + 1], texture[k + 1][i + 1], texture[k + 1][i]]
                self.add_polygon(surface, points, corner_texture, _subtract(_centre(points), middle))

        if close_start:
            facing = _subtract(centres[0], centres[1])
            self.add_polygon(surface, rings[0], _cap_texture(texture[0], corner_count), facing)
        if close_end:
            facing = _subtract(centres[-1], centres[-2])
            self.add_polygon(surface, rings[-1], _cap_texture(texture[-1], corner_count), facing)


def _cap_texture(ring: list[TexturePoint], corner_count: int) -> list[TexturePoint]:
    """Texture for the end of a tube, taken from the part of the surface next to it."""
    if corner_count == 4:
        def inwards(value):
            return value + 0.12 if value < 0.5 else value - 0.12

        across, along = ring[0]
        runs_across = ring[0][0] != ring[1][0]
        if runs_across:
            return [(0.1, along), (0.9, along), (0.9, inwards(along)), (0.1, inwards(along))]
        return [(across, 0.1), (across, 0.9), (inwards(across), 0.9), (inwards(across), 0.1)]

    return [
        (across * 0.9 + 0.05, along) if i % 2 else (across * 0.9, 1 - along)
        for i, (across, along) in enumerate(ring[:corner_count])
    ]


def _subtract(a: Point, b: Point) -> Point:
    return a[0] - b[0], a[1] - b[1], a[2] - b[2]


def _dot(a: Point, b: Point) -> float:
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _cross(a: Point, b: Point) -> Point:
    return a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]


def _centre(points: list[Point]) -> Point:
    return tuple(sum(point[axis] for point in points) / len(points) for axis in range(3))
