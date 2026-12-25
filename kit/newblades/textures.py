"""Named surfaces: which part of which texture sheet looks like what.

Fittings (guards, grips and pommels) use ITMELEEREST, an original texture of both games.
Blades use NEWBLADES_BLADES, our own sheet. It has one strip per surface, from left to right,
with the tip at the top. `build_blade_texture.py` draws it from the original blade sheet.
"""

from dataclasses import dataclass

FITTINGS_SHEET = "ITMELEEREST"
BLADES_SHEET = "NEWBLADES_BLADES"

SHEET_SIZE = 512  # all positions below are given for a sheet of 512 x 512 pixels
STRIP_WIDTH = 30  # width of one strip on our blade sheet


@dataclass(frozen=True)
class Region:
    sheet: str
    left: float
    top: float
    right: float
    bottom: float

    def on_sheet(self, across: float, along: float) -> tuple[float, float]:
        """Turns a position on this region (0 to 1) into one on the sheet, one pixel off the border."""
        across = min(max(across, 0), 1)
        along = min(max(along, 0), 1)
        return (
            (self.left + 1 + across * (self.right - self.left - 2)) / SHEET_SIZE,
            (self.top + 1 + along * (self.bottom - self.top - 2)) / SHEET_SIZE,
        )


# Where each blade surface comes from on the original sheet ITMELEEBLADES: left, top, right, bottom.
# The order is the order of the strips on our own sheet.
ORIGINAL_BLADE_REGIONS = {
    "blue ornament": (0, 0, 45, 256),
    "rusted wave": (45, 0, 89.5, 256),
    "light ornament": (89.5, 0, 137, 256),
    "grey rune": (137, 0, 184, 256),
    "plain steel": (184, 0, 231, 256),
    "knotwork": (231, 0, 277.5, 256),
    "rusty inscription": (277.5, 0, 324.5, 256),
    "clean inscription": (324.5, 0, 371, 256),
    "stepped steel": (371, 0, 419, 256),
    "worn steel": (426, 3, 462, 254),
    "gothic carving": (469, 3, 507, 256),
    "pale steel": (0, 256, 44, 512),
    "blood-stained ornament": (44, 256, 89, 512),
    "gold rings": (89, 256, 137, 512),
    "grey leaf": (137, 256, 184, 512),
    "rusty plate": (382, 262, 509, 388),
    "steel plate": (380, 389.5, 512, 512),
}

FITTING_REGIONS = {
    # wrappings
    "studded leather": (0, 0, 40.5, 121),
    "red cloth": (40.5, 0, 81.5, 121),
    "bronze filigree": (81.5, 0, 122.5, 121),
    "dark wool": (122.5, 0, 163.5, 121),
    "diamond bands": (163.5, 0, 204, 121),
    "silver-green wire": (204, 0, 246.5, 121),
    "red lattice": (246.5, 0, 287, 121),
    "ochre hide": (0, 121, 41, 243),
    "golden braid": (41, 121, 82, 243),
    "bronze lacing": (82, 121, 123.5, 243),
    "white cord": (123.5, 121, 161, 243),
    "brown leather": (161, 121, 203.5, 243),
    "ribbed cord": (203.5, 121, 246.5, 243),
    # wood and horn
    "dark wood": (393, 2, 420, 510),
    "red wood": (437, 2, 466, 510),
    "pale wood": (480, 2, 507, 510),
    "blue wrap": (437, 160, 466, 284),
    "light horn": (292, 163, 340, 181),
    "dark horn": (288, 217, 345, 235),
    # metal
    "beast chrome": (0, 243, 194.5, 298.5),
    "engraved wings": (0, 298.5, 194.5, 354.5),
    "black gold": (0, 354.5, 194.5, 410),
    "spotted iron": (194.5, 243, 389, 299),
    "rusted copper": (194.5, 299, 389, 355),
    "polished steel": (197, 356, 388, 411),
    "copper scrollwork": (0, 410, 139, 447),
    "carved copper": (0, 447, 139, 479),
    "dark plate": (2, 481, 93, 510),
    # round and winged ornaments
    "gold disc": (139, 412, 204.5, 474.5),
    "black disc": (204.5, 412, 266, 474.5),
    "bronze disc": (266, 412, 326, 474.5),
    "silver disc": (326, 412, 389, 474.5),
    "winged ornament": (140, 477, 230, 508),
    "violet gem": (240, 469, 286.5, 510.5),
}

SURFACES = {name: Region(FITTINGS_SHEET, *box) for name, box in FITTING_REGIONS.items()}
for _i, _name in enumerate(ORIGINAL_BLADE_REGIONS):
    SURFACES[_name] = Region(BLADES_SHEET, _i * STRIP_WIDTH, 0, (_i + 1) * STRIP_WIDTH, SHEET_SIZE)
