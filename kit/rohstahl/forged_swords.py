"""The newer swords, which have a texture painted just for them.

Their parts are finished shapes in builder/forged/parts.json. Here they get the same form as the swords
from swords.toml, so that the pack can hold both.
"""

import json
from dataclasses import dataclass

from . import paths
from .mesh import Mesh
from .parts import BLADES
from .shapes.grip import GRIP_LENGTHS
from .shapes.painted_blade import PaintedBlade
from .swords import KINDS, TIERS, Stats, Sword, item_name, load_swords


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
    def sheets(self) -> set[str]:
        """The textures of its parts. Most swords have one of their own for all parts."""
        return {shape["own"]["sheet"] for shape, _ in self.shapes}

    def build(self) -> Mesh:
        mesh = Mesh()
        for shape, start in self.shapes:
            mesh.add_painted(shape, start)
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


def written_by_the_converter(sword: Sword | ForgedSword) -> bool:
    """Whether convert_pack.mjs writes the .3DS file of a sword, and not Blender."""
    return isinstance(sword, ForgedSword) or isinstance(BLADES[sword.blade], PaintedBlade)
