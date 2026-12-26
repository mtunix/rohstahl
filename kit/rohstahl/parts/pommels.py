"""All pommels. Sizes are in cm."""

from ..shapes.hooked_hilt import HookedPommel
from ..shapes.pommel import FishtailPommel, PlatePommel, RingPommel, TurnedPommel, WheelPommel

POMMELS = {
    "Hammered cap": TurnedPommel(
        surface="spotted iron",
        profile=[(0, 1.55, 1.35), (1.3, 1.35, 1.15)],
    ),
    "Iron nut": TurnedPommel(
        surface="sooty steel",
        profile=[(0, 1.5, 1.4), (0.6, 2.15, 1.9), (2.3, 2.15, 1.9), (3, 1.4, 1.3)],
    ),
    "Silver disc": WheelPommel("silver disc", radius=2.7, half_rim=0.95, half_middle=1.6),
    "Black wheel": WheelPommel("black disc", radius=3.2, half_rim=1.2, half_middle=2),
    "Fishtail": FishtailPommel(
        surface="polished steel",
        profile=[(0, 1.2, 1.05), (1.8, 1.75, 1.15), (4.1, 3.7, 0.85), (4.6, 3.3, 0.6)],
    ),
    "Rusted ring": RingPommel("rusted copper", outer_radius=2.8, inner_radius=1.5, half_thickness=0.75),
    "Skull-breaker spike": TurnedPommel(
        surface="beast chrome",
        profile=[(0, 1.25, 1.1), (0.9, 2.1, 1.9), (2, 1.45, 1.3), (6, 0.02, 0.02)],
    ),
    "Violet gem": WheelPommel("violet gem", radius=2.7, half_rim=0.8, half_middle=1.75, corners=6),
    "Winged cap": PlatePommel(
        surface="winged ornament",
        outline=[
            (0, -2.6), (0, 2.6), (0.9, 3.9), (1.7, 3.4), (3.3, 1.5), (3.3, -1.5), (1.7, -3.4),
            (0.9, -3.9),
        ],
        texture=[
            (0.1, 0.12), (0.9, 0.12), (0.99, 0.3), (0.95, 0.5), (0.7, 0.95), (0.3, 0.95),
            (0.05, 0.5), (0.01, 0.3),
        ],
        folded_rim=True,
    ),
    "Gold disc": WheelPommel("gold disc", radius=2.7, half_rim=0.95, half_middle=1.6),
    "Gilded knob": TurnedPommel(
        surface="black gold",
        profile=[(0, 1.2, 1.1), (1.1, 2.35, 2.1), (2.6, 2.35, 2.1), (3.7, 1.1, 1)],
    ),
    "Bronze disc": WheelPommel("bronze disc", radius=2.75, half_rim=0.95, half_middle=1.65),
    "Horn claw": TurnedPommel(
        surface="dark horn",
        profile=[(0, 1.3, 1.15), (1.2, 2.1, 1.8), (3.4, 1.5, 1.3), (6.4, 0.02, 0.02)],
    ),
    "Lobed iron": PlatePommel(
        surface="spotted iron",
        outline=[
            (0, -2.9), (0, 2.9), (1, 3.3), (2, 2.7), (3.2, 1.2), (3.5, 0), (3.2, -1.2), (2, -2.7),
            (1, -3.3),
        ],
        half_thickness=1.15,
        folded_rim=True,
    ),
    "Steel almond": PlatePommel(
        surface="polished steel",
        outline=[
            (0, -1.3), (0, 1.3), (0.8, 2.9), (1.5, 3.4), (2.3, 2.6), (3, 0), (2.3, -2.6),
            (1.5, -3.4), (0.8, -2.9),
        ],
        half_thickness=1.05,
    ),
    "Iron ball": TurnedPommel(
        surface="spotted iron",
        profile=[(0, 1.3, 1.25), (0.9, 2.15, 2.1), (2.3, 2.4, 2.3), (3.6, 1.8, 1.75), (4.3, 0.7, 0.7)],
        corners=8,
    ),
    "Long dark knob": TurnedPommel(
        surface="sooty steel",
        profile=[(0, 1.2, 1.1), (1, 1.4, 1.25), (4.2, 2.2, 1.9), (5.3, 1.5, 1.3)],
    ),
    "Beaked steel": PlatePommel(
        surface="polished steel",
        outline=[(0, -1.45), (0, 1.45), (1.8, 2.6), (3.8, 3.7), (4.3, 2.9), (3.4, 0), (1.7, -1.7)],
        folded_rim=True,
    ),
    "Copper drum": TurnedPommel(
        surface="copper scrollwork",
        profile=[(0, 1.4, 1.3), (0.5, 2.2, 2), (2.4, 2.2, 2), (2.9, 1.6, 1.5)],
        corners=8,
    ),
    "Bone claw": TurnedPommel(
        surface="light horn",
        profile=[(0, 1.3, 1.15), (1, 1.9, 1.7), (3, 1.5, 1.3), (5.4, 0.3, 0.3)],
    ),
    # each belongs to a grip of the same material
    "Antler hook": HookedPommel("wound antler hilt"),
    "Riveted iron hook": HookedPommel("wooden hilt with iron hook"),
    "Sewn leather hook": HookedPommel("sewn leather hilt"),
    "Laced leather hook": HookedPommel("laced leather hilt"),
    "Wooden hook": HookedPommel("sinew-bound hilt"),
}
