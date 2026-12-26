"""All grips. Every grip comes in three lengths, see GRIP_LENGTHS in shapes/grip.py."""

from ..shapes.grip import Grip
from ..shapes.hooked_hilt import HookedGrip

GRIPS = {
    "Red rag": Grip("red cloth", "waisted"),
    "Pale wood": Grip("pale wood", "stick", one_piece=True),
    "Ribbed cord": Grip("ribbed cord", "straight", ring_surface="spotted iron"),
    "Dark wool": Grip("dark wool", "straight", ring_surface="sooty steel"),
    "Studded leather": Grip("studded leather", "bottle", ring_surface="polished steel"),
    "Red lattice": Grip("red lattice", "waisted", ring_surface="beast chrome"),
    "Diamond bands": Grip("diamond bands", "bottle", ring_surface="polished steel"),
    "Silver-green wire": Grip("silver-green wire", "straight", ring_surface="polished steel"),
    "White cord with gold caps": Grip("white cord", "waisted"),
    "Brown leather": Grip("brown leather", "straight", ring_surface="polished steel"),
    "Ochre hide": Grip("ochre hide", "straight"),
    "Bronze lacing": Grip("bronze lacing", "bottle"),
    "Bronze filigree": Grip("bronze filigree", "waisted"),
    "Golden braid": Grip("golden braid", "waisted"),
    "Tool handle": Grip("dark wood", "stick", one_piece=True),
    "Blue-wrapped wood": Grip("blue wrap", "straight", ring_surface="spotted iron"),
    "Studs over leather": Grip(
        "studded leather", "straight",
        second_surface="brown leather",
        ring_surface="polished steel",
    ),
    "Wool over cord": Grip(
        "dark wool", "straight",
        second_surface="ribbed cord",
        ring_surface="spotted iron",
    ),
    "Red lattice over wire": Grip(
        "red lattice", "waisted",
        second_surface="silver-green wire",
        ring_surface="polished steel",
    ),
    "Diamonds over studs": Grip(
        "diamond bands", "bottle",
        second_surface="studded leather",
        ring_surface="sooty steel",
    ),
    "Hide over wool": Grip("ochre hide", "straight", second_surface="dark wool", ring_surface="spotted iron"),
    "Cord over wood": Grip("ribbed cord", "stick", second_surface="dark wood", ring_surface="spotted iron"),
    # each has a hooked pommel of the same material
    "Wound antler": HookedGrip("wound antler hilt"),
    "Antler with strip": HookedGrip("antler hilt with strip"),
    "Riveted wood": HookedGrip("wooden hilt with iron hook"),
    "Sewn leather": HookedGrip("sewn leather hilt"),
    "Laced leather": HookedGrip("laced leather hilt"),
    "Sinew-bound wood": HookedGrip("sinew-bound hilt"),
}
