"""Collects everything the builder page needs to know: part shapes, surfaces and the finished swords."""

from .mesh import Mesh
from .own_textures import GROUPS, REPLACEMENTS, SHEET_SIZE, STEELS
from .parts import BLADES, GRIPS, GUARDS, POMMELS
from .shapes.grip import GRIP_LENGTHS, PROFILES, Grip
from .shapes.guard import KnuckleBowGuard
from .swords import load_swords

# Stand-ins that show which part of a grip a triangle belongs to.
WRAPPING, SECOND_WRAPPING, RING = "brown leather", "red cloth", "polished steel"
GRIP_ROLES = {WRAPPING: "wrapping", SECOND_WRAPPING: "second", RING: "ring"}


def collect() -> dict:
    return {
        "sheetSize": SHEET_SIZE,
        "sheets": sorted({group.sheet for group in GROUPS.values()}),
        "surfaces": _surfaces(),
        "gripLengths": GRIP_LENGTHS,
        "blades": [
            {"name": name, "length": blade.length, "surface": _own(blade.surface), "mesh": _mesh_of(blade)}
            for name, blade in BLADES.items()
        ],
        "guards": [_guard(name, guard) for name, guard in GUARDS.items()],
        "grips": {profile: _grip(profile) for profile in PROFILES},
        "pommels": [
            {"name": name, "surface": _own(pommel.surface), "mesh": _mesh_of(pommel, 0)}
            for name, pommel in POMMELS.items()
        ],
        "swords": [_sword(sword) for sword in load_swords()],
    }


def _own(surface: str) -> str:
    return REPLACEMENTS.get(surface, surface)


def _surfaces() -> list[dict]:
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


def _guard(name: str, guard) -> dict:
    # Only a knuckle bow depends on the length of the grip.
    lengths = GRIP_LENGTHS if isinstance(guard, KnuckleBowGuard) else {"any": GRIP_LENGTHS["one-hand"]}
    return {
        "name": name,
        "surface": _own(guard.surface),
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


def _sword(sword) -> dict:
    """A finished sword as a starting point for the builder."""
    grip = GRIPS[sword.grip]
    blade = BLADES[sword.blade]
    two_halves = grip.second_surface or (sword.grip_length == "two-hand" and not grip.one_piece)
    steel = _own(blade.surface)
    assert steel in STEELS, steel
    return {
        "name": sword.name,
        "tier": sword.tier,
        "design": {
            "blade": sword.blade,
            "bladeLength": sword.blade_length or blade.length,
            "steel": steel,
            "guard": sword.guard,
            "guardSurface": _own(GUARDS[sword.guard].surface),
            "gripShape": grip.profile,
            "gripLength": sword.grip_length,
            "wrapping": grip.surface,
            "secondWrapping": (grip.second_surface or grip.surface) if two_halves else None,
            "ring": grip.ring_surface if two_halves else None,
            "pommel": sword.pommel,
            "pommelSurface": _own(POMMELS[sword.pommel].surface),
        },
        "gothic1": vars(sword.gothic1),
        "gothic2": vars(sword.gothic2),
    }
