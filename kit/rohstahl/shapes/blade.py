"""Blades: a diamond cross-section that changes from station to station, ending in a tip."""

from dataclasses import dataclass, field, replace

from ..mesh import Mesh

LEFT, RIDGE, RIGHT = 0, 1, 2


@dataclass(frozen=True)
class Station:
    """The cross-section at one distance from the guard."""

    distance: float | tuple[float, float, float]  # one for all, or for the left edge, ridge and right edge
    across: tuple[float, float, float]  # position of the left edge, ridge and right edge
    half_thickness: float  # at the ridge
    texture: tuple[float, float, float] = (0, 0.5, 1)  # across the surface, for the same three lines

    @property
    def distances(self) -> tuple[float, float, float]:
        return self.distance if isinstance(self.distance, tuple) else (self.distance,) * 3


@dataclass(frozen=True)
class Thorn:
    """A flat spike on one edge. The right edge has positive `edge` values, the left one negative."""

    start: float  # distance from the guard where it begins and ends
    end: float
    edge: float  # position of the blade's edge there
    tip_distance: float
    tip_across: float
    half_thickness: float = 0.4
    sunk_in: float = 0.6  # it starts a little inside the blade


@dataclass(frozen=True)
class Blade:
    surface: str
    texture_along: list[tuple[float, float]]  # (distance, position on the strip): 1 = guard end, 0 = tip
    stations: list[Station]
    tip: tuple[float, float] | None = None  # (distance, across); without a tip the blade is cut off
    fork: tuple[float, float] | None = None  # (distance, across) of two tips, one on each side
    thorns: list[Thorn] = field(default_factory=list)

    @property
    def length(self) -> float:
        ends = [max(station.distances) for station in self.stations]
        ends += [point[0] for point in (self.tip, self.fork) if point]
        return max(ends)

    def resized(self, length: float) -> "Blade":
        """The same blade longer or shorter. Width and thickness change less than the length."""
        scale = length / self.length
        wider, thicker = scale**0.5, scale**0.25

        def resize_point(point):
            return point and (point[0] * scale, point[1] * wider)

        return replace(
            self,
            texture_along=[(distance * scale, along) for distance, along in self.texture_along],
            stations=[
                Station(
                    tuple(distance * scale for distance in station.distances),
                    tuple(y * wider for y in station.across),
                    station.half_thickness * thicker,
                    station.texture,
                )
                for station in self.stations
            ],
            tip=resize_point(self.tip),
            fork=resize_point(self.fork),
            thorns=[
                Thorn(
                    thorn.start * scale,
                    thorn.end * scale,
                    thorn.edge * wider,
                    thorn.tip_distance * scale,
                    thorn.tip_across * wider,
                    thorn.half_thickness * thicker,
                    thorn.sunk_in * wider,
                )
                for thorn in self.thorns
            ],
        )

    def add_to(self, mesh: Mesh):
        for side in (1, -1):
            self._add_side(mesh, side)
        self._add_end(mesh, self.stations[0], facing=1)
        if not self.tip and not self.fork:
            self._add_end(mesh, self.stations[-1], facing=-1)
        if self.fork:
            self._add_inside_of_fork(mesh)
        for thorn in self.thorns:
            self._add_thorn(mesh, thorn)

    def _along(self, distance: float) -> float:
        """Position on the texture strip for a distance from the guard."""
        for (start, first), (end, last) in zip(self.texture_along, self.texture_along[1:]):
            if distance <= end:
                return first + (last - first) * (distance - start) / (end - start)
        return self.texture_along[-1][1]

    def _points(self, station: Station, side: int):
        heights = (0, side * station.half_thickness, 0)
        return [(-d, y, z) for d, y, z in zip(station.distances, station.across, heights)]

    def _texture(self, station: Station):
        return [(across, self._along(d)) for across, d in zip(station.texture, station.distances)]

    def _add_side(self, mesh: Mesh, side: int):
        facing = (0, 0, side)
        halves = ((LEFT, RIDGE), (RIDGE, RIGHT))

        for station, following in zip(self.stations, self.stations[1:]):
            near, far = self._points(station, side), self._points(following, side)
            near_texture, far_texture = self._texture(station), self._texture(following)
            for a, b in halves:
                points = [near[a], near[b], far[b], far[a]]
                texture = [near_texture[a], near_texture[b], far_texture[b], far_texture[a]]
                mesh.add_polygon(self.surface, points, texture, facing)

        last = self._points(self.stations[-1], side)
        last_texture = self._texture(self.stations[-1])
        if self.tip:
            distance, across = self.tip
            tip_texture = (0.5, self._along(distance))
            for a, b in halves:
                points = [last[a], last[b], (-distance, across, 0)]
                mesh.add_polygon(self.surface, points, [last_texture[a], last_texture[b], tip_texture], facing)
        if self.fork:
            distance, across = self.fork
            for edge, y in ((LEFT, -across), (RIGHT, across)):
                middle = (last_texture[RIDGE][0] + last_texture[edge][0]) / 2
                points = [last[RIDGE], last[edge], (-distance, y, 0)]
                texture = [last_texture[RIDGE], last_texture[edge], (middle, self._along(distance))]
                mesh.add_polygon(self.surface, points, texture, facing)

    def _add_end(self, mesh: Mesh, station: Station, facing: int):
        front, back = self._points(station, 1), self._points(station, -1)
        texture = self._texture(station)
        mesh.add_polygon(self.surface, [*front, back[RIDGE]], [*texture, texture[RIDGE]], (facing, 0, 0))

    def _add_inside_of_fork(self, mesh: Mesh):
        station = self.stations[-1]
        front, back = self._points(station, 1)[RIDGE], self._points(station, -1)[RIDGE]
        across, along = self._texture(station)[RIDGE]
        distance, tip_across = self.fork
        for y in (-tip_across, tip_across):
            texture = [(across, along), (across + 0.05, along), (0.5, self._along(distance))]
            mesh.add_polygon(self.surface, [front, back, (-distance, y, 0)], texture, (0, -y, 0))

    def _add_thorn(self, mesh: Mesh, thorn: Thorn):
        direction = -1 if thorn.edge < 0 else 1
        edge_texture, middle_texture = (0.97, 0.8) if direction > 0 else (0.03, 0.2)

        y = thorn.edge - direction * thorn.sunk_in
        middle_distance = (thorn.start + thorn.end) / 2
        start, end, tip = (-thorn.start, y, 0), (-thorn.end, y, 0), (-thorn.tip_distance, thorn.tip_across, 0)
        start_texture = (edge_texture, self._along(thorn.start))
        middle_point_texture = (middle_texture, self._along(middle_distance))
        end_texture = (edge_texture, self._along(thorn.end))

        for side in (1, -1):
            middle = (-middle_distance, y, side * thorn.half_thickness)
            first_half = [start_texture, middle_point_texture, end_texture]
            second_half = [middle_point_texture, end_texture, end_texture]
            mesh.add_polygon(self.surface, [start, middle, tip], first_half, (0, 0, side))
            mesh.add_polygon(self.surface, [middle, end, tip], second_half, (0, 0, side))
