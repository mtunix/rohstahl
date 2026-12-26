"""Collects everything the builder page needs to know: part shapes, surfaces and the finished swords."""

import json
import tomllib

from . import paths
from .mesh import Mesh
from .own_textures import GROUPS, REPLACEMENTS, SHEET_SIZE
from .parts import BLADES, GRIPS, GUARDS, POMMELS
from .shapes.grip import GRIP_LENGTHS, PROFILES, Grip
from .shapes.guard import KnuckleBowGuard
from .shapes.hooked_hilt import HookedGrip, HookedPommel
from .shapes.painted_blade import PaintedBlade
from .swords import load_swords
from .textures import BLADES_SHEET, FITTINGS_FROM_BLADES, FITTINGS_SHEET, HILTS_SHEET, SURFACES
from .textures import SHEET_SIZE as SETTLED_SHEET_SIZE

# Stand-ins that show which part of a grip a triangle belongs to.
WRAPPING, SECOND_WRAPPING, RING = "brown leather", "red cloth", "polished steel"
GRIP_ROLES = {WRAPPING: "wrapping", SECOND_WRAPPING: "second", RING: "ring"}


OWN = "own"  # the surface of a part with a picture painted just for it

# The painted wrapping that comes closest. The builder takes it when somebody goes on to another grip.
SIMILAR_WRAPPINGS = {
    "Wound antler": "black leather",
    "Antler with strip": "bone plates",
    "Riveted wood": "riveted oak",
    "Sewn leather": "brown leather",
    "Laced leather": "black leather",
    "Sinew-bound wood": "hemp rope",
}

# In front of the names of the surfaces that the swords of the pack use, because some painted ones have the same name.
SETTLED = "original "


def collect(with_game_texture: bool = False) -> dict:
    """The parts of the kit, with the new parts that bring their own textures in front.

    The hilts of the pack use ITMELEEREST, a texture of the games that is not in this repository.
    Without it they get painted surfaces that come close.
    """
    sheets = [BLADES_SHEET, FITTINGS_SHEET] if with_game_texture else [BLADES_SHEET]
    return _with_styles(_with_forged_parts(_kit_parts(sheets)))


def _with_forged_parts(data: dict) -> dict:
    forged = json.loads(paths.BUILDER_FORGED.read_text(encoding="utf-8"))
    for key, new in forged.items():
        data[key] = {**new, **data[key]} if isinstance(new, dict) else [*new, *data[key]]
    return data


def _with_styles(data: dict) -> dict:
    """Writes the styles from builder/styles.toml next to every shape, surface and sword."""
    styles = tomllib.loads(paths.BUILDER_STYLES.read_text(encoding="utf-8"))
    data["styles"] = list(styles)
    for kind in ("blades", "guards", "pommels", "surfaces"):
        for entry in data[kind]:
            known_as = {entry["name"], entry.get("label")}
            entry["styles"] = [style for style, names in styles.items() if known_as & set(names[kind])]
    for name, grip in data["grips"].items():
        grip["styles"] = [style for style, names in styles.items() if name in names["grips"]]

    # A sword has the style of its blade.
    of_blade = {blade["name"]: blade["styles"] for blade in data["blades"]}
    for sword in data["swords"]:
        sword["styles"] = of_blade[sword["design"]["blade"]]
    return data


def _kit_parts(settled_sheets: list[str]) -> dict:
    def look(surface: str) -> str:
        """The surface as in the pack, or the painted one that takes its place."""
        return SETTLED + surface if SURFACES[surface].sheet in settled_sheets else _painted(surface)

    return {
        "sheetSize": SHEET_SIZE,
        "sheets": [*settled_sheets, HILTS_SHEET, *sorted({group.sheet for group in GROUPS.values()})],
        "sheetsInTheGames": [FITTINGS_SHEET],
        "surfaces": [*_settled_surfaces(settled_sheets), *_painted_surfaces()],
        "firstWrapping": look("brown leather"),
        "firstRing": look("polished steel"),
        "gripLengths": GRIP_LENGTHS,
        "blades": [
            {"name": name, "length": blade.length, "surface": look(blade.surface), "mesh": _mesh_of(blade)}
            for name, blade in BLADES.items()
            if not isinstance(blade, PaintedBlade)  # these come with the forged parts
        ],
        "guards": [_guard(name, guard, look) for name, guard in GUARDS.items()],
        "grips": {
            **{name: _hooked_grip(name, grip) for name, grip in GRIPS.items() if isinstance(grip, HookedGrip)},
            **{profile: _grip(profile) for profile in PROFILES},
        },
        "pommels": [
            *(_hooked_pommel(name, pommel) for name, pommel in POMMELS.items() if isinstance(pommel, HookedPommel)),
            *(
                {"name": name, "surface": look(pommel.surface), "mesh": _mesh_of(pommel, 0)}
                for name, pommel in POMMELS.items()
                if not isinstance(pommel, HookedPommel)
            ),
        ],
        "swords": [_sword(sword, look) for sword in load_swords()],
    }


def _painted(surface: str) -> str:
    return REPLACEMENTS.get(surface, surface)


def _settled_surfaces(sheets: list[str]) -> list[dict]:
    """The surfaces of the pack that are on these sheets, in the same form as the painted ones."""
    kinds = {name: kind for kind, group in GROUPS.items() if kind != "steel" for name in group.names}

    def kind_of(name: str) -> str:
        if name in FITTINGS_FROM_BLADES:
            return "metal"
        return "steel" if SURFACES[name].sheet == BLADES_SHEET else kinds[_painted(name)]

    scale = SHEET_SIZE / SETTLED_SHEET_SIZE
    return [
        {
            "name": SETTLED + name,
            "label": name,
            "group": "settled",
            "kind": kind_of(name),
            "sheet": region.sheet,
            "box": [
                region.left * scale,
                region.top * scale,
                (region.right - region.left) * scale,
                (region.bottom - region.top) * scale,
            ],
            **({"onItsSide": True} if region.on_its_side else {}),
        }
        for name, region in SURFACES.items()
        if region.sheet in sheets
    ]


def _painted_surfaces() -> list[dict]:
    return [
        {
            "name": name,
            "kind": kind,
            "sheet": group.sheet,
            "box": [*group.place(name), group.width, group.height],
        }
        for kind, group in GROUPS.items()
        for name in group.names
    ]


def _guard(name: str, guard, look) -> dict:
    # Only a knuckle bow depends on the length of the grip.
    lengths = GRIP_LENGTHS if isinstance(guard, KnuckleBowGuard) else {"any": GRIP_LENGTHS["one-hand"]}
    return {
        "name": name,
        "surface": look(guard.surface),
        "meshes": {length_name: _mesh_of(guard, length) for length_name, length in lengths.items()},
    }


def _grip(profile: str) -> dict:
    """One grip shape in all lengths, in one piece and in two halves."""
    whole = Grip(WRAPPING, profile, one_piece=True)
    halves = Grip(WRAPPING, profile, second_surface=SECOND_WRAPPING, ring_surface=RING)
    return {
        length_name: {"whole": _mesh_of(whole, length_name), "halves": _mesh_of(halves, length_name)}
        for length_name in GRIP_LENGTHS
    }


def _hooked_grip(name: str, grip: HookedGrip) -> dict:
    meshes = {length_name: _mesh_with_picture(grip, length_name) for length_name in GRIP_LENGTHS}
    return {
        "own": _picture_of(meshes["one-hand"]),
        "new": True,
        "similar": SIMILAR_WRAPPINGS[name],
        **{length_name: {"whole": {"wrapping": mesh}} for length_name, mesh in meshes.items()},
    }


def _hooked_pommel(name: str, pommel: HookedPommel) -> dict:
    mesh = _mesh_with_picture(pommel, 0)
    return {
        "name": name, "new": True, "kind": "metal", "surface": OWN, "own": _picture_of(mesh), "mesh": {"all": mesh},
    }  # fmt: skip


def _mesh_with_picture(part, *arguments) -> dict:
    """Like `_mesh_of`, but every corner has two places: one on any material and one on the picture of the part."""
    mesh = Mesh()
    part.add_to(mesh, *arguments)
    places = [place for triangle in mesh.triangles for place in triangle.on_surface]
    (first_across, last_across), (first_along, last_along) = ((min(values), max(values)) for values in zip(*places))

    corners, faces = {}, []
    for triangle in mesh.triangles:
        for point, (across, along), on_sheet in zip(triangle.points, triangle.on_surface, triangle.texture_points):
            # On the picture the hook comes first, on a material the end next to the guard.
            on_material = (
                (across - first_across) / (last_across - first_across),
                (last_along - along) / (last_along - first_along),
            )
            corner = tuple(round(value, 6) + 0.0 for value in (*point, *on_material, *on_sheet))
            faces.append(corners.setdefault(corner, len(corners)))
    return {
        "corners": [value for corner in corners for value in corner[:5]],
        "faces": faces,
        "own": {"sheet": HILTS_SHEET, "texture": [value for corner in corners for value in corner[5:]]},
    }


def _picture_of(mesh: dict) -> dict:
    """The part of the sheet that a mesh shows: left, top, width and height."""
    places = mesh["own"]["texture"]
    (left, right), (top, bottom) = ((min(values), max(values)) for values in (places[::2], places[1::2]))
    height = SHEET_SIZE / 2  # the sheet is twice as wide as high
    return {
        "sheet": HILTS_SHEET,
        "box": [round(value) for value in (left * SHEET_SIZE, top * height, (right - left) * SHEET_SIZE, (bottom - top) * height)],
    }


def _mesh_of(part, *arguments) -> dict[str, dict]:
    """Corners and triangles of a part. Those of a grip are sorted by role.

    A corner is x, y, z in cm and its position on the surface: across, along.
    """
    mesh = Mesh()
    part.add_to(mesh, *arguments)
    roles = {}
    for triangle in mesh.triangles:
        role = GRIP_ROLES[triangle.surface] if isinstance(part, Grip) else "all"
        corners, faces = roles.setdefault(role, ({}, []))
        for point, texture in zip(triangle.points, triangle.on_surface):
            corner = tuple(round(value, 5) + 0.0 for value in (*point, *texture))
            faces.append(corners.setdefault(corner, len(corners)))
    return {
        role: {"corners": [value for corner in corners for value in corner], "faces": faces}
        for role, (corners, faces) in roles.items()
    }


def _sword(sword, look) -> dict:
    """A finished sword as a starting point for the builder."""
    grip = GRIPS[sword.grip]
    blade = BLADES[sword.blade]
    return {
        "name": sword.name,
        "german": sword.german_name,
        "tier": sword.tier,
        "design": {
            "blade": sword.blade,
            "bladeLength": sword.blade_length or blade.length,
            "steel": OWN if isinstance(blade, PaintedBlade) else look(blade.surface),
            "guard": sword.guard,
            "guardSurface": look(sword.guard_part.surface),
            **_grip_design(sword, grip, look),
            "pommel": sword.pommel,
            "pommelSurface": OWN if isinstance(sword.pommel_part, HookedPommel) else look(sword.pommel_part.surface),
        },
        "gothic1": vars(sword.gothic1),
        "gothic2": vars(sword.gothic2),
    }


def _grip_design(sword, grip, look) -> dict:
    """The settings of the grip. All swords need the same order, because saved ones are compared by their links."""
    if isinstance(grip, HookedGrip):
        return {
            "gripShape": sword.grip, "gripLength": sword.grip_length, "wrapping": OWN, "secondWrapping": None, "ring": None,
        }  # fmt: skip
    two_halves = grip.second_surface or (sword.grip_length == "two-hand" and not grip.one_piece)
    return {
        "gripShape": grip.profile,
        "gripLength": sword.grip_length,
        "wrapping": look(grip.surface),
        "secondWrapping": look(grip.second_surface or grip.surface) if two_halves else None,
        "ring": look(grip.ring_surface) if two_halves and grip.ring_surface else None,
    }
