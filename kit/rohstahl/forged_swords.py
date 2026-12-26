"""The newer swords, which have a texture painted just for them.

Their parts are finished shapes in builder/forged/parts.json. Here they get the same form as the swords
from swords.toml, so that the pack can hold both.
"""

import json
from dataclasses import dataclass

from . import paths
from .mesh import Mesh, Point, TexturePoint
from .shapes.grip import GRIP_LENGTHS
from .swords import KINDS, TIERS, Stats, Sword, item_name, load_swords


@dataclass(frozen=True)
class PaintedTriangle:
    """Like `Triangle`, but with positions on the whole sheet instead of on a named surface."""

    points: list[Point]
    sheet: str
    texture_points: list[TexturePoint]


@dataclass(frozen=True)
class ForgedSword:
    name: str
    german_name: str
    tier: str
    kind: str
    design: dict  # names of the parts, as in the builder
    gothic1: Stats
    gothic2: Stats
    shapes: tuple[tuple[dict, float], ...]  # the mesh of every part, and how far it is moved along the sword

    def __post_init__(self):
        for setting, allowed in (("tier", TIERS), ("kind", KINDS)):
            if getattr(self, setting) not in allowed:
                raise ValueError(f"{self.name}: unknown {setting}. Possible: {', '.join(allowed)}")

    @property
    def item_name(self) -> str:
        return item_name(self.name)

    @property
    def is_two_handed(self) -> bool:
        return self.kind == "two-hander"

    @property
    def part_names(self) -> tuple[str, ...]:
        return tuple(self.design[part] for part in ("blade", "guard", "gripShape", "pommel"))

    @property
    def sheet(self) -> str:
        """All parts of a sword share one texture."""
        return self.shapes[0][0]["own"]["sheet"]

    def build(self) -> Mesh:
        mesh = Mesh()
        for shape, start in self.shapes:
            corners, texture = shape["corners"], shape["own"]["texture"]
            for i in range(0, len(shape["faces"]), 3):
                face = shape["faces"][i : i + 3]
                points = [(corners[n * 5] + start, corners[n * 5 + 1], corners[n * 5 + 2]) for n in face]
                on_sheet = [(texture[n * 2], texture[n * 2 + 1]) for n in face]
                mesh.triangles.append(PaintedTriangle(points, shape["own"]["sheet"], on_sheet))
        return mesh


def load_forged_swords() -> list[ForgedSword]:
    parts = json.loads(paths.BUILDER_FORGED.read_text(encoding="utf-8"))
    blades, guards, pommels = ({part["name"]: part for part in parts[key]} for key in ("blades", "guards", "pommels"))

    def shapes_of(design: dict) -> tuple[tuple[dict, float], ...]:
        length = design["gripLength"]
        guard = guards[design["guard"]]["meshes"]
        return (
            (blades[design["blade"]]["mesh"]["all"], 0),
            ((guard.get("any") or guard[length])["all"], 0),
            (parts["grips"][design["gripShape"]][length]["whole"]["wrapping"], 0),
            (pommels[design["pommel"]]["mesh"]["all"], GRIP_LENGTHS[length]),
        )

    return [
        ForgedSword(
            name=entry["name"],
            german_name=entry["german"],
            tier=entry["quality"],
            kind=entry["kind"],
            design=entry["design"],
            gothic1=Stats(**entry["gothic1"]),
            gothic2=Stats(**entry["gothic2"]),
            shapes=shapes_of(entry["design"]),
        )
        for entry in parts["swords"]
    ]


def load_all_swords() -> list[Sword | ForgedSword]:
    """Everything that is in the pack: the swords from swords.toml first, then the newer ones."""
    return [*load_swords(), *load_forged_swords()]
