"""Our own texture sheets, painted from scratch by `painting`. The builder uses them.

This file only says where each surface is. The names are the ones used in `painting`.
Every name may exist only once, also across the kinds.
"""

from dataclasses import dataclass

SHEET_SIZE = 1024
FITTINGS_SHEET = "ROHSTAHL_FITTINGS"
STEELS_SHEET = "ROHSTAHL_STEELS"

WRAPPINGS = [
    "brown leather", "black leather", "tan spiral", "studded leather", "red lattice", "black lattice",
    "bronze lacing", "ochre hide", "grey fur", "dark wool", "red cloth", "green cloth",
    "ribbed cord", "blue wrap", "white cord", "hemp rope", "golden braid", "steel wire",
    "gold wire", "silver-green wire", "diamond bands", "bronze filigree", "snake skin", "lizard scales",
    "bone plates", "dark wood", "red wood", "pale wood", "riveted oak",
]  # fmt: skip
METALS = [
    "polished steel", "spotted iron", "black iron", "dark plate", "blued iron", "brass",
    "rusted copper", "verdigris", "carved copper", "copper scrollwork", "black gold", "knotted gold",
    "knotted silver", "beast chrome", "engraved wings", "inscribed iron", "light horn", "dark horn",
]  # fmt: skip
DISCS = [
    "silver disc", "black disc", "bronze disc", "gold disc", "rusted disc", "sun disc", "steel star",
    "inscribed disc", "knot disc", "quatrefoil disc", "violet gem", "red gem", "green gem", "blue gem",
]  # fmt: skip
STEELS = [
    "plain steel", "fullered steel", "twin-fullered steel", "worn steel", "rusted steel", "blackened steel",
    "folded steel", "tempered steel", "blued steel", "knotwork steel", "inscribed steel", "gold-inlaid steel",
    "engraved gold", "blood-stained steel", "bronze", "ore steel",
]  # fmt: skip


@dataclass(frozen=True)
class Group:
    """Surfaces of the same size, placed next to each other on a sheet."""

    sheet: str
    names: list[str]
    top: int
    width: int
    height: int

    def place(self, name: str) -> tuple[int, int]:
        """Left and top corner of a surface in pixels."""
        row, column = divmod(self.names.index(name), SHEET_SIZE // self.width)
        return column * self.width, self.top + row * self.height


GROUPS = {
    "wrapping": Group(FITTINGS_SHEET, WRAPPINGS, top=0, width=64, height=192),
    "metal": Group(FITTINGS_SHEET, METALS, top=384, width=256, height=64),
    "disc": Group(FITTINGS_SHEET, DISCS, top=704, width=80, height=80),
    "steel": Group(STEELS_SHEET, STEELS, top=0, width=64, height=1024),
}

# Which of our own surfaces takes the place of a surface used in the part lists.
# Names that are missing here are the same in both.
REPLACEMENTS = {
    "winged ornament": "engraved wings",
    "blue ornament": "blued steel",
    "rusted wave": "rusted steel",
    "light ornament": "knotwork steel",
    "grey rune": "inscribed steel",
    "knotwork": "knotwork steel",
    "rusty inscription": "rusted steel",
    "clean inscription": "inscribed steel",
    "stepped steel": "plain steel",
    "gothic carving": "folded steel",
    "pale steel": "twin-fullered steel",
    "blood-stained ornament": "blood-stained steel",
    "gold rings": "engraved gold",
    "grey leaf": "fullered steel",
    "rusty plate": "blackened steel",
    "steel plate": "tempered steel",
}
