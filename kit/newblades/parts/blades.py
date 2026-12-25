"""All blades. Distances run from the guard to the tip, sizes are in cm."""

import math

from ..shapes.blade import Blade, Station, Thorn


def symmetric(distance, half_width, half_thickness, texture=0.5, offset=0):
    """A station with two equal edges. `texture` is how much of the strip each half uses, up to 0.5."""
    across = (offset - half_width, offset, offset + half_width)
    return Station(distance, across, half_thickness, (0.5 - texture, 0.5, 0.5 + texture))


def single_edged(distance, back, ridge, edge, half_thickness, texture=(0.9, 0.5, 0.03)):
    """A station with a blunt back on the left and the cutting edge on the right."""
    return Station(distance, (back, ridge, edge), half_thickness, texture)


def curved(drop, length, sizes):
    """Stations of a sabre that bends away by `drop` cm over its `length`."""
    return [
        symmetric(distance, half_width, half_thickness, offset=-drop * (distance / length) ** 2)
        for distance, half_width, half_thickness in sizes
    ]


def flame(start, end, distances):
    """Stations of a flame blade: it swings from side to side and gets narrower."""
    stations = []
    for distance in distances:
        progress = (distance - start) / (end - start)
        swing = 1.05 * (1 - 0.45 * progress) * math.sin((distance - start) / 25 * 2 * math.pi)
        stations.append(
            symmetric(distance, 2.25 - 0.75 * progress, 0.8 - 0.36 * progress, texture=0.33, offset=swing)
        )
    return stations


def whole_strip(length, start=0.98, end=0.02):
    """Spreads the texture strip evenly over the blade."""
    return [(0, start), (length, end)]


WHOLE_STRIP = (0, 0.45, 1)  # back, ridge and edge of a single-edged blade, using the full width
HAMMERED = (0.02, 0.55, 0.02)  # the same dark border on both edges

BLADES = {
    "Stepped blade": Blade(
        surface="stepped steel",
        texture_along=[(0, 1), (31, 0.59), (35, 0.51), (66, 0.14), (77, 0.02)],
        stations=[
            symmetric(0, 3.3, 0.75),
            symmetric(31, 3.05, 0.7),
            symmetric(35, 2.25, 0.62),
            symmetric(66, 1.75, 0.5),
        ],
        tip=(77, 0),
    ),
    "Snapped stub": Blade(
        surface="rusty inscription",
        texture_along=[(0, 1), (44, 0.36)],
        stations=[
            symmetric(0, 3, 0.8),
            symmetric(14, 2.95, 0.75),
            symmetric(27, 2.8, 0.7),
            Station((44, 35.5, 32.5), (-2.4, -0.5, 2.75), 0.6, (0.02, 0.42, 0.98)),
        ],
    ),
    "Clipped knife": Blade(
        surface="worn steel",
        texture_along=whole_strip(54),
        stations=[
            single_edged(0, -1.6, -0.3, 1.9, 0.65, texture=WHOLE_STRIP),
            single_edged(14, -1.7, -0.3, 2, 0.62, texture=WHOLE_STRIP),
            single_edged(31, -1.8, 0, 2.7, 0.55, texture=WHOLE_STRIP),
            single_edged(37, -1.8, 0.2, 3.2, 0.52, texture=WHOLE_STRIP),
            single_edged(43.5, 0.1, 1.1, 3.2, 0.45, texture=(0.3, 0.6, 1)),
            single_edged(49, 1.1, 1.8, 2.8, 0.35, texture=(0.5, 0.7, 0.97)),
        ],
        tip=(54, 2),
    ),
    "Hollow leaf": Blade(
        surface="grey leaf",
        texture_along=[(0, 1), (20, 0.5), (32, 0.28), (54, 0.04)],
        stations=[
            symmetric(0, 2.5, 0.8),
            symmetric(11, 2.05, 0.75),
            symmetric(20, 2.15, 0.75),
            symmetric(32, 3.3, 0.75, texture=0.48),
            symmetric(41, 2.75, 0.6, texture=0.4),
        ],
        tip=(54, 0),
    ),
    "Golden spearhead": Blade(
        surface="gold rings",
        texture_along=[(0, 1), (24, 0.5), (27, 0.43), (56, 0.07)],
        stations=[
            symmetric(0, 2.4, 0.8),
            symmetric(6, 2.2, 0.8),
            symmetric(24, 2, 0.75),
            symmetric(26, 3.6, 0.7, texture=0.48),
            symmetric(34, 3, 0.7, texture=0.43),
            symmetric(45, 2, 0.55, texture=0.32),
        ],
        tip=(57, 0),
    ),
    "Sheet-iron slab": Blade(
        surface="rusty plate",
        texture_along=whole_strip(61),
        stations=[
            single_edged(0, -2.3, 0, 2.3, 0.5),
            single_edged(27, -2.5, 0, 2.9, 0.48),
            single_edged(29.5, -2.5, 0, 2.1, 0.46),
            single_edged(32.5, -2.5, 0, 3.1, 0.46),
            single_edged(49, -2.7, 0, 3.7, 0.42),
            single_edged((56, 58.5, 61), -2.3, 0.4, 3.4, 0.36),
        ],
    ),
    "Falchion": Blade(
        surface="steel plate",
        texture_along=whole_strip(73),
        stations=[
            single_edged(0, -1.8, -0.4, 1.8, 0.7),
            single_edged(25, -1.9, -0.3, 2.3, 0.65),
            single_edged(47, -2, 0.1, 3.6, 0.55),
            single_edged(57, -1.7, 0.4, 4, 0.5),
            single_edged(66, -0.7, 1, 3.2, 0.4, texture=(0.8, 0.5, 0.03)),
        ],
        tip=(73, 1.1),
    ),
    "Sabre": Blade(
        surface="plain steel",
        texture_along=whole_strip(79),
        stations=curved(
            drop=8.5,
            length=79,
            sizes=[
                (0, 1.9, 0.7), (13, 1.85, 0.68), (26, 1.8, 0.65), (39, 1.75, 0.6), (50, 1.75, 0.55),
                (54, 2.35, 0.52), (67, 1.95, 0.42),
            ],
        ),
        tip=(80, -8.4),
    ),
    "Blue ornament blade": Blade(
        surface="blue ornament",
        texture_along=[(0, 0.985), (36, 0.56), (42, 0.46), (70, 0.12), (82, 0.01)],
        stations=[
            symmetric(0, 2.7, 0.8, texture=0.42),
            symmetric(10, 3.2, 0.78),
            symmetric(35, 3.2, 0.75, texture=0.48),
            symmetric(42, 1.8, 0.7, texture=0.25),
            symmetric(70, 1.4, 0.5, texture=0.19),
        ],
        tip=(82, 0),
        thorns=[
            Thorn(29, 36, 3.2, 43, 5.4),
            Thorn(29, 36, -3.2, 43, -5.4),
        ],
    ),
    "Rusted wave": Blade(
        surface="rusted wave",
        texture_along=whole_strip(90, 0.99, 0.01),
        stations=[
            symmetric(0, 2.6, 0.7),
            Station(19, (-2.65, 0, 1.9), 0.66, (0, 0.5, 0.9)),
            symmetric(24, 2.65, 0.65),
            symmetric(34, 2.7, 0.62),
            symmetric(41, 2.05, 0.6, texture=0.42),
            symmetric(49.5, 2.65, 0.57),
            symmetric(56, 1.95, 0.55, texture=0.42),
            symmetric(63, 2.5, 0.5),
            symmetric(70, 1.8, 0.47, texture=0.42),
            symmetric(77, 2.2, 0.42, texture=0.48),
        ],
        tip=(90, 0),
    ),
    "Broad pale blade": Blade(
        surface="pale steel",
        texture_along=whole_strip(95),
        stations=[
            symmetric(0, 2.95, 0.8),
            symmetric(32, 2.8, 0.75),
            symmetric(62, 2.5, 0.62),
            symmetric(85, 2.15, 0.5),
            symmetric(91, 1.45, 0.4, texture=0.36),
        ],
        tip=(95.5, 0),
    ),
    "Waisted knotwork": Blade(
        surface="knotwork",
        texture_along=whole_strip(99),
        stations=[
            symmetric(0, 2.1, 0.85, texture=0.4),
            symmetric(7, 1.45, 0.85, texture=0.3),
            symmetric(12, 1.6, 0.85, texture=0.32),
            symmetric(15, 3, 0.8),
            symmetric(21, 2.65, 0.78),
            symmetric(60, 2.3, 0.62),
            symmetric(87, 1.85, 0.48),
        ],
        tip=(99, 0),
    ),
    "Thorned gothic": Blade(
        surface="gothic carving",
        texture_along=whole_strip(105),
        stations=[
            symmetric(0, 2.4, 0.85),
            symmetric(34, 2.35, 0.78),
            symmetric(68, 2.05, 0.65),
            symmetric(90, 1.6, 0.5, texture=0.42),
        ],
        tip=(105, 0),
        thorns=[
            Thorn(9, 15, 2.35, 20, 5),
            Thorn(19, 25, -2.35, 30, -4.8),
            Thorn(29, 35, 2.35, 40, 4.6),
            Thorn(39, 45, -2.35, 50, -4.4),
            Thorn(49, 55, 2.35, 60, 4.1),
            Thorn(59, 65, -2.35, 70, -3.8),
        ],
    ),
    "Hammered gate bar": Blade(
        surface="rusty plate",
        texture_along=whole_strip(104),
        stations=[
            Station(0, (-2.2, 0, 2.2), 0.9, HAMMERED),
            Station(7, (-3.9, 0, 3.6), 0.85, HAMMERED),
            Station(30, (-3.9, 0, 4), 0.8, HAMMERED),
            Station(33, (-2.9, 0, 4), 0.8, HAMMERED),
            Station(37, (-4, 0, 3.9), 0.8, HAMMERED),
            Station(62, (-4.1, 0, 3.7), 0.75, HAMMERED),
            Station(65, (-4.1, 0, 2.6), 0.75, HAMMERED),
            Station(69, (-3.9, 0, 3.9), 0.7, HAMMERED),
            Station(90, (-3.7, 0, 3.4), 0.6, HAMMERED),
            Station((96, 104, 99), (-2.3, 0, 1.9), 0.45, HAMMERED),
        ],
    ),
    "War blade with lugs": Blade(
        surface="worn steel",
        texture_along=whole_strip(113),
        stations=[
            symmetric(0, 1.7, 0.95, texture=0.3),
            symmetric(15, 1.5, 0.95, texture=0.3),
            symmetric(19, 2.8, 0.85),
            symmetric(70, 2.5, 0.7),
            symmetric(101, 1.95, 0.5, texture=0.42),
        ],
        tip=(113, 0),
        thorns=[
            Thorn(12, 17, 1.7, 22, 5.6),
            Thorn(12, 17, -1.7, 22, -5.6),
        ],
    ),
    "Rune flame": Blade(
        surface="grey rune",
        texture_along=[(0, 0.985), (38, 0.59), (45, 0.5), (121, 0.03)],
        stations=[
            symmetric(0, 2.7, 0.95, texture=0.45),
            symmetric(8, 3.3, 0.9),
            symmetric(38, 3.2, 0.85),
            symmetric(45, 2.2, 0.8, texture=0.33),
            *flame(45, 109, [51, 57.5, 64, 70, 76, 82.5, 89, 95, 101, 109]),
        ],
        tip=(121, 0),
    ),
    "Forked horror": Blade(
        surface="blood-stained ornament",
        texture_along=[(0, 0.985), (44, 0.56), (52, 0.45), (86, 0.2), (126, 0.02)],
        stations=[
            symmetric(0, 2.5, 0.95, texture=0.42),
            symmetric(9, 3.4, 0.9),
            symmetric(44, 3.4, 0.85, texture=0.48),
            symmetric(52, 2, 0.8, texture=0.25),
            symmetric(84, 1.8, 0.7, texture=0.22),
            symmetric((106, 100, 106), 4.1, 0.6),
        ],
        fork=(126, 2),
        thorns=[
            Thorn(37, 45, 3.4, 53, 6.4),
            Thorn(37, 45, -3.4, 53, -6.4),
        ],
    ),
    "Notched old blade": Blade(
        surface="rusty inscription",
        texture_along=whole_strip(70),
        stations=[
            symmetric(0, 2.5, 0.75),
            symmetric(17, 2.45, 0.72),
            Station(19.5, (-2.4, 0, 1.65), 0.7, (0, 0.5, 0.85)),
            symmetric(22, 2.4, 0.7),
            symmetric(36, 2.3, 0.66),
            Station(38, (-1.55, 0, 2.3), 0.64, (0.17, 0.5, 1)),
            symmetric(41, 2.25, 0.62),
            symmetric(60, 2, 0.5),
        ],
        tip=(70, 0.5),
    ),
    "Hooked ditch knife": Blade(
        surface="rusty plate",
        texture_along=whole_strip(56),
        stations=[
            single_edged(0, -1.6, 0, 1.7, 0.55),
            single_edged(20, -1.8, 0, 1.9, 0.5),
            single_edged(34, -1.7, 0.3, 2.3, 0.46),
            single_edged(43, -1.2, 1.2, 3.4, 0.42),
            single_edged(50, 0.4, 2.6, 4.6, 0.36),
        ],
        tip=(53, 7.6),
    ),
    "Plain greatblade": Blade(
        surface="clean inscription",
        texture_along=whole_strip(116),
        stations=[
            symmetric(0, 2.7, 0.95),
            symmetric(40, 2.65, 0.88),
            symmetric(84, 2.4, 0.7),
            symmetric(106, 1.9, 0.5, texture=0.45),
        ],
        tip=(116, 0),
    ),
    "Broad round-tipped blade": Blade(
        surface="worn steel",
        texture_along=whole_strip(76),
        stations=[
            symmetric(0, 2.95, 0.72),
            symmetric(34, 2.85, 0.66),
            symmetric(62, 2.6, 0.52),
            symmetric(71, 1.85, 0.42, texture=0.4),
        ],
        tip=(76, 0),
    ),
    "Great war knife": Blade(
        surface="steel plate",
        texture_along=whole_strip(110),
        stations=[
            single_edged(0, -1.52, -0.1, 1.9, 0.9),
            single_edged(24, -1.25, 0.25, 2.35, 0.85),
            single_edged(48, -1.28, 0.3, 2.5, 0.78),
            single_edged(70, -1.8, -0.1, 2.25, 0.68),
            single_edged(88, -2.74, -1, 1.4, 0.56),
            single_edged(100, -3.36, -2.1, -0.3, 0.45),
        ],
        tip=(111, -4.2),
    ),
    "Ornamented short blade": Blade(
        surface="light ornament",
        texture_along=[(0, 0.985), (19, 0.665), (23, 0.6), (56, 0.03)],
        stations=[
            symmetric(0, 2.8, 0.8, texture=0.48),
            symmetric(18, 2.9, 0.78),
            symmetric(23, 2.35, 0.72, texture=0.4),
            symmetric(44, 2.2, 0.6, texture=0.37),
        ],
        tip=(56, 0),
    ),
    "Stiff thrusting blade": Blade(
        surface="pale steel",
        texture_along=whole_strip(103),
        stations=[
            symmetric(0, 2, 1.1, texture=0.4),
            symmetric(12, 1.75, 1.1, texture=0.36),
            symmetric(60, 1.4, 0.95, texture=0.3),
            symmetric(92, 0.95, 0.7, texture=0.22),
        ],
        tip=(103, 0),
    ),
    "Blood-dark blade": Blade(
        surface="blood-stained ornament",
        texture_along=[(0, 0.985), (37, 0.56), (44, 0.46), (80, 0.02)],
        stations=[
            symmetric(0, 2.5, 0.85, texture=0.42),
            symmetric(8, 2.95, 0.82),
            symmetric(36, 2.8, 0.78, texture=0.48),
            symmetric(44, 1.85, 0.7, texture=0.25),
            symmetric(68, 1.5, 0.52, texture=0.2),
        ],
        tip=(80, 0),
    ),
    "Gothic greatblade": Blade(
        surface="gothic carving",
        texture_along=whole_strip(122),
        stations=[
            symmetric(0, 1.9, 1, texture=0.36),
            symmetric(13, 1.75, 1, texture=0.34),
            symmetric(18, 3.1, 0.95),
            symmetric(58, 2.85, 0.82),
            symmetric(100, 2.1, 0.58, texture=0.46),
        ],
        tip=(122, 0),
        thorns=[
            Thorn(16, 22, 2.9, 11, 5.3),
            Thorn(16, 22, -2.9, 11, -5.3),
        ],
    ),
    "Rune short blade": Blade(
        surface="grey rune",
        texture_along=[(0, 0.985), (24, 0.59), (28, 0.52), (55, 0.03)],
        stations=[
            symmetric(0, 2.4, 0.8, texture=0.45),
            symmetric(6, 2.75, 0.78),
            symmetric(24, 2.7, 0.74),
            symmetric(28, 2.05, 0.7, texture=0.34),
            symmetric(43, 1.75, 0.55, texture=0.3),
        ],
        tip=(55, 0),
    ),
    "Forward-bent blade": Blade(
        surface="worn steel",
        texture_along=whole_strip(58),
        stations=[
            single_edged(0, -1.7, -0.2, 1.6, 0.7, texture=WHOLE_STRIP),
            single_edged(12, -2.3, -0.8, 1, 0.68, texture=WHOLE_STRIP),
            single_edged(25, -2.1, -0.4, 1.5, 0.62, texture=WHOLE_STRIP),
            single_edged(38, -1.2, 0.7, 3.1, 0.56, texture=WHOLE_STRIP),
            single_edged(48, 0.2, 1.8, 3.8, 0.46, texture=(0.05, 0.5, 1)),
        ],
        tip=(58, 3),
    ),
    "Knotwork sabre": Blade(
        surface="knotwork",
        texture_along=whole_strip(83),
        stations=curved(
            drop=7,
            length=83,
            sizes=[
                (0, 2, 0.75), (15, 2, 0.72), (30, 1.95, 0.68), (45, 1.9, 0.62), (59, 1.8, 0.55),
                (72, 1.45, 0.44),
            ],
        ),
        tip=(83.5, -7.6),
    ),
}
