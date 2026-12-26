"""All guards. Sizes are in cm.

The points of a path are (across the blade, towards the tip, half height, half thickness).
"""

from ..shapes.guard import BarGuard, DiscGuard, KnuckleBowGuard, mirrored

GUARDS = {
    "Wooden block": BarGuard(
        surface="pale wood",
        path=mirrored([(0, 0, 1.5, 1.7), (4.4, 0, 1.35, 1.5)]),
        turn_texture=True,
    ),
    "Bent iron bar": BarGuard(
        surface="spotted iron",
        path=[
            (-9, -2, 0.85, 0.75),
            (-4, 0, 1, 0.95),
            (0, 0, 1.3, 1.35),
            (4, 0, 1, 0.95),
            (8.5, 2.6, 0.85, 0.75),
        ],
    ),
    "Dark disc": DiscGuard("sooty steel", half_width=4.7, half_thickness=3.3, half_height=0.65),
    "Rusted cross": BarGuard(
        surface="rusted copper",
        path=mirrored([(0, 0, 1.6, 1.5), (3.2, 0, 1, 1), (8.6, 0, 1, 0.9), (10.2, 0, 1.6, 1.05)]),
    ),
    "Riveted steel cross": BarGuard(
        surface="polished steel",
        path=mirrored([(0, 0, 1.75, 1.6), (4.2, 0.35, 1.15, 1.15), (11, 2, 1.4, 0.95)]),
    ),
    "Drooping copper": BarGuard(
        surface="carved copper",
        path=mirrored([
            (0, 0, 1.6, 1.5),
            (4.5, -0.3, 1.1, 1.05),
            (8, -1.9, 1, 0.9),
            (9.6, -4.2, 0.8, 0.7),
        ]),
    ),
    "Copper S-curve": BarGuard(
        surface="copper scrollwork",
        path=[
            (-8.4, -5, 0.6, 0.6),
            (-8.8, -2.2, 0.9, 0.8),
            (-5.5, -0.2, 1.05, 0.95),
            (0, 0, 1.55, 1.45),
            (5.5, 0.2, 1.05, 0.95),
            (8.8, 2.2, 0.9, 0.8),
            (8.4, 5, 0.6, 0.6),
        ],
    ),
    "Eagle wings": BarGuard(
        surface="engraved wings",
        path=mirrored([
            (0, 0.3, 2.5, 1.5),
            (3.4, 0.4, 1.6, 1.1),
            (8.5, 1.9, 2.3, 0.9),
            (13, 5, 0.7, 0.5),
        ]),
    ),
    "Beast bar": BarGuard(
        surface="beast chrome",
        path=mirrored([
            (0, 0, 1.9, 1.6),
            (3.4, 0, 1.25, 1.1),
            (9.4, 0.3, 1.2, 1),
            (11.4, 0.5, 1.95, 1.25),
        ]),
    ),
    "Dark crescent": BarGuard(
        surface="sooty steel",
        path=mirrored([
            (0, 0, 1.9, 1.5),
            (4.8, 0.9, 1.5, 1.1),
            (8.3, 3.6, 1, 0.8),
            (9.6, 7.6, 0.25, 0.3),
        ]),
        texture_from_middle=True,
    ),
    "Golden horns": BarGuard(
        surface="black gold",
        path=mirrored([
            (0, 0, 1.9, 1.6),
            (4.6, 0.3, 1.35, 1.15),
            (8.8, 2.6, 1, 0.9),
            (10.2, 6.4, 0.7, 0.6),
            (9.4, 10, 0.15, 0.2),
        ]),
    ),
    "Long parrying cross": BarGuard(
        surface="polished steel",
        path=mirrored([
            (0, 0, 2, 1.75),
            (4.4, 0, 1.15, 1.15),
            (13.4, 0.2, 1.05, 0.95),
            (15.2, 0.3, 1.8, 1.15),
        ]),
    ),
    "Silver claws": BarGuard(
        surface="beast chrome",
        path=mirrored([
            (0, 0.2, 2.3, 1.7),
            (4, 0, 1.5, 1.2),
            (8.6, -1.2, 1.2, 1),
            (12.2, 0.6, 0.9, 0.7),
            (13.6, 5.2, 0.15, 0.2),
        ]),
    ),
    "Heavy iron cross": BarGuard(
        surface="spotted iron",
        path=mirrored([(0, 0, 1.9, 1.6), (5, 0.2, 1.35, 1.15), (12.5, 1, 1.7, 1.05)]),
    ),
    "Dark horns": BarGuard(
        surface="dark horn",
        path=mirrored([
            (0, 0, 2.1, 1.8),
            (5, -0.2, 1.65, 1.4),
            (10, 1.3, 1.25, 1.1),
            (13.4, 5.4, 0.8, 0.7),
            (13.7, 10.5, 0.1, 0.12),
        ]),
        texture_from_middle=True,
    ),
    "Short iron bar": BarGuard(
        surface="spotted iron",
        path=mirrored([(0, 0, 1.4, 1.4), (6.2, 0, 1.2, 1.1)]),
    ),
    "Copper plate": DiscGuard("copper scrollwork", half_width=5.2, half_thickness=2.9, half_height=0.55),
    "Iron V": BarGuard(
        surface="spotted iron",
        path=mirrored([(0, 0, 1.8, 1.5), (3.6, 0.8, 1.25, 1.1), (9.2, 5.4, 0.85, 0.8)]),
    ),
    "Back-curled steel": BarGuard(
        surface="polished steel",
        path=mirrored([
            (0, 0, 1.6, 1.5),
            (5.4, 0.5, 1.1, 1.05),
            (9, -0.3, 0.95, 0.9),
            (10.4, -3, 0.55, 0.6),
        ]),
    ),
    "Carved copper cross": BarGuard(
        surface="carved copper",
        path=mirrored([(0, 0, 1.7, 1.5), (4, 0, 1.1, 1.05), (10, 0.2, 1.1, 0.95), (12, 0.4, 1.8, 1.1)]),
    ),
    "Knuckle bow": KnuckleBowGuard(
        surface="polished steel",
        path=[
            (-8.2, 1.6, 0.7, 0.75),
            (-5, 0.2, 1, 0.95),
            (0, 0, 1.45, 1.4),
            (3.6, -0.2, 1, 0.95),
            (5.3, -2, 0.65, 0.8),
        ],
    ),
    "Dark collar": BarGuard(
        surface="sooty steel",
        path=mirrored([(0, 0, 1.5, 1.6), (3.3, 0, 1.2, 1.3)]),
    ),
    "Broken cross": BarGuard(
        surface="rusted copper",
        path=[
            (-3.4, 0.2, 0.75, 0.8),
            (-2.6, 0, 1.1, 1),
            (0, 0, 1.55, 1.45),
            (3.2, 0, 1, 1),
            (9.2, -0.7, 1.2, 0.95),
        ],
    ),
}
