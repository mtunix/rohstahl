"""Reads swords.toml and builds the swords described there."""

import tomllib
from dataclasses import dataclass, replace
from pathlib import Path

from .mesh import Mesh
from .parts import BLADES, GRIPS, GUARDS, POMMELS
from .shapes.grip import GRIP_LENGTHS
from .textures import SURFACES

SWORDS_FILE = Path(__file__).parent.parent / "swords.toml"

TIERS = ("scrap", "common", "fine", "master")
KINDS = ("short sword", "one-hander", "long sword", "two-hander")

# All item and file names start with this. Do not change it after a release: other mods rely on it.
ITEM_PREFIX = "ItMw_RS_"


@dataclass(frozen=True)
class Stats:
    damage: int
    strength: int  # needed to use the sword
    value: int
    range: int


@dataclass(frozen=True)
class Sword:
    name: str
    tier: str
    kind: str
    blade: str
    guard: str
    grip: str
    grip_length: str
    pommel: str
    gothic1: Stats
    gothic2: Stats
    german_name: str = ""
    blade_length: float | None = None  # None keeps the length of the blade as it is in the catalogue
    guard_surface: str | None = None  # None keeps the surface that the part has in the catalogue
    pommel_surface: str | None = None

    def __post_init__(self):
        allowed_values = {
            "tier": TIERS,
            "kind": KINDS,
            "blade": BLADES,
            "guard": GUARDS,
            "grip": GRIPS,
            "grip_length": GRIP_LENGTHS,
            "pommel": POMMELS,
        }
        for setting, allowed in allowed_values.items():
            value = getattr(self, setting)
            if value not in allowed:
                raise ValueError(f'{self.name}: unknown {setting} "{value}". Possible: {", ".join(allowed)}')
        for surface in (self.guard_surface, self.pommel_surface):
            if surface and surface not in SURFACES:
                raise ValueError(f'{self.name}: unknown surface "{surface}". Possible: {", ".join(SURFACES)}')

    @property
    def item_name(self) -> str:
        return item_name(self.name)

    @property
    def is_two_handed(self) -> bool:
        return self.kind == "two-hander"

    @property
    def part_names(self) -> tuple[str, ...]:
        return self.blade, self.guard, self.grip, self.pommel

    @property
    def guard_part(self):
        return _with_surface(GUARDS[self.guard], self.guard_surface)

    @property
    def pommel_part(self):
        return _with_surface(POMMELS[self.pommel], self.pommel_surface)

    def build(self) -> Mesh:
        blade = BLADES[self.blade]
        if self.blade_length:
            blade = blade.resized(self.blade_length)
        grip_length = GRIP_LENGTHS[self.grip_length]

        mesh = Mesh()
        blade.add_to(mesh)
        self.guard_part.add_to(mesh, grip_length)
        GRIPS[self.grip].add_to(mesh, self.grip_length)
        self.pommel_part.add_to(mesh, grip_length)
        return mesh


def item_name(sword_name: str) -> str:
    """Name of the script instance and the model file, for example ItMw_RS_RedLeaf."""
    return ITEM_PREFIX + "".join(letter for letter in sword_name if letter.isalpha())


def _with_surface(part, surface: str | None):
    return replace(part, surface=surface) if surface else part


def load_swords(file: Path = SWORDS_FILE) -> list[Sword]:
    with open(file, "rb") as opened:
        entries = tomllib.load(opened)["sword"]
    return [
        Sword(**{**entry, "gothic1": Stats(**entry["gothic1"]), "gothic2": Stats(**entry["gothic2"])})
        for entry in entries
    ]
