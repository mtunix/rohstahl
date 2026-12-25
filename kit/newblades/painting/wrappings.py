"""Wrappings and woods for grips. The top of the picture is next to the guard."""

import numpy as np

from .brushes import Canvas, Relief, fill, line, mix, repeat, round_bar, smooth_step

# --- building blocks ---------------------------------------------------------------------------


def leather(canvas: Canvas, tone: str, wear: float = 0.25) -> Relief:
    """Smooth leather with fine creases and lighter, rubbed spots."""
    creases = np.abs(canvas.noise(1.6, 1.1)) + 0.6 * np.abs(canvas.noise(3.5, 2.2))
    height = 0.9 * np.minimum(creases, 0.7) + 0.35 * canvas.noise(9)
    paint = fill(canvas, tone) * (1 + 0.16 * canvas.noise(7) + 0.07 * canvas.noise(0.7))[..., None]
    rubbed = smooth_step(canvas.noise(8, 14), 0.25, 1.1) * wear
    return Relief(mix(paint, paint * 1.5 + 0.05, rubbed), height, 0.22)


def cord(canvas: Canvas, tone: str, step: float, slant: float = 0.0, thickness: float = 1.6, dirt=0.35) -> Relief:
    """A cord wound around the grip, one turn next to the other."""
    position = canvas.y + slant * canvas.x + 0.35 * canvas.noise(9, 3)
    across = repeat(position, step)
    height = thickness * round_bar(across, step / 2)
    twist = repeat(canvas.x * 0.8 + position * 0.9, 2.6)
    height = height + 0.28 * round_bar(twist, 1.3)

    turn = np.floor(position / step).astype(int)
    shades = canvas.random.uniform(0.82, 1.14, turn.max() - turn.min() + 1)[turn - turn.min()]
    paint = fill(canvas, tone) * (shades * (1 + 0.1 * canvas.noise(1.2)))[..., None]
    paint = mix(paint, paint * 0.45, dirt * smooth_step(canvas.noise(10, 16), 0.0, 1.0))
    return Relief(paint, height, 0.12)


def wire(canvas: Canvas, tone: str, step: float, second_tone: str | None = None) -> Relief:
    """Twisted metal wire: two strands wound together."""
    position = canvas.y + 0.12 * canvas.x
    across = repeat(position, step)
    height = 1.3 * round_bar(across, step / 2)
    turn = np.floor(position / step).astype(int)
    direction = np.where(turn % 2 == 0, 1, -1)
    strand = repeat(canvas.x * 0.75 + direction * across, 3.2)
    height = height + 0.75 * round_bar(strand, 1.6)
    paint = fill(canvas, tone)
    if second_tone:
        paint = mix(paint, second_tone, (turn % 3 == 0) * 1.0)
    paint = paint * (1 + 0.12 * canvas.noise(5))[..., None]
    return Relief(paint, height, 0.75)


def crossed_bands(canvas: Canvas, base: Relief, tone: str, step: float, half_width: float, raised=1.5, gloss=0.3):
    """Two bands wound in opposite directions over a base, going over and under each other."""
    slope = step / (canvas.width / 2)  # bands meet at the edges, where the picture is mirrored
    result = base
    order = np.floor(canvas.y / step * 2 + canvas.x / canvas.width * 2).astype(int) % 2
    for direction in (1, -1):
        across = repeat(canvas.y + direction * slope * canvas.x, step) / np.hypot(1, slope)
        on_band = line(across, half_width)
        on_top = 0.45 * ((order == 0) == (direction == 1))
        band_height = raised * (0.55 + 0.45 * round_bar(across, half_width * 1.15)) + on_top
        paint = fill(canvas, tone) * (1 + 0.13 * canvas.noise(2.5) + 0.08 * canvas.noise(0.6))[..., None]
        edge = line(np.abs(across) - half_width * 0.72, 0.35)
        paint = mix(paint, paint * 0.62, 0.7 * edge)
        higher = on_band * (band_height > result.height - 0.2 * raised)
        result = Relief(
            mix(result.colour, paint, higher),
            result.height * (1 - higher) + band_height * higher,
            np.asarray(result.gloss) * (1 - higher) + gloss * higher,
        )
    return result


def with_collars(
    canvas: Canvas, body: Relief, tone: str, size: float = 15, style: str = "rings", gloss=0.5
) -> Relief:
    """Adds a band at both ends: metal `rings`, a wound `cord` or a `plain` strip."""
    from_end = np.minimum(canvas.y, canvas.height - canvas.y)
    inside = 1 - smooth_step(from_end, size - 0.6, size + 0.6)
    height = 2.2 + canvas.flat()
    if style == "rings":
        height = height + 1.1 * round_bar(from_end - size * 0.22, size * 0.2)
        height = height + 1.1 * round_bar(from_end - size * 0.8, size * 0.2)
        beads = round_bar(repeat(canvas.x, 6.4), 2.6) * round_bar(from_end - size * 0.51, 2.4)
        height = height + 1.1 * beads
    elif style == "cord":
        height = height + 1.2 * round_bar(repeat(from_end, size / 4), size / 8)
    else:
        height = height + 0.8 * round_bar(from_end - size / 2, size * 0.7)
    paint = fill(canvas, tone) * (1 + 0.16 * canvas.noise(3) + 0.08 * canvas.noise(0.6))[..., None]
    shadow = 1 - 0.55 * line(from_end - size - 1.6, 1.4, 2.4)
    return Relief(
        mix(body.colour * shadow[..., None], paint, inside),
        body.height * (1 - inside) + height * inside,
        np.asarray(body.gloss) * (1 - inside) + gloss * inside,
    )


def wood(canvas: Canvas, tone: str, dark: str, stretch: float = 1.0) -> Relief:
    """Wood with the grain running along the grip."""
    bend = 2.6 * canvas.noise(14, 60)
    grain = np.sin((canvas.x + bend) * 1.15 * stretch + 2.2 * canvas.noise(5, 70))
    fibres = canvas.noise(0.5, 16)
    pores = smooth_step(canvas.noise(0.45, 7), 0.75, 1.3)
    paint = mix(fill(canvas, tone), dark, np.clip(0.42 + 0.3 * grain + 0.32 * fibres, 0, 1))
    paint = mix(paint, paint * 0.4, pores)
    return Relief(paint, 0.5 * fibres + 0.3 * grain - 1.0 * pores, 0.2)


def studs(
    canvas: Canvas, base: Relief, tone: str, step_x: float, step_y: float, radius: float, gloss=0.8
) -> Relief:
    """Round nail heads in staggered rows."""
    row = np.floor(canvas.y / step_y).astype(int)
    dx = repeat(canvas.x + (row % 2) * step_x / 2, step_x)
    dy = repeat(canvas.y, step_y)
    distance = np.hypot(dx, dy)
    on_stud = line(distance, radius)
    shadow = 1 - 0.5 * line(np.hypot(dx - 0.8, dy - 1.1), radius + 0.9, 1.6)
    paint = fill(canvas, tone) * (1 + 0.15 * canvas.noise(2))[..., None]
    height = 1.0 + 1.9 * round_bar(distance, radius * 1.05)
    return Relief(
        mix(base.colour * shadow[..., None], paint, on_stud),
        base.height * (1 - on_stud) + height * on_stud,
        np.asarray(base.gloss) * (1 - on_stud) + gloss * on_stud,
    )


def scales(canvas: Canvas, tone: str, dark: str, step_x: float, step_y: float) -> Relief:
    """Overlapping scales that point to the pommel."""
    height, shade = canvas.flat(-9), canvas.flat()
    for row in range(int(canvas.height / step_y) + 1, -3, -1):  # each row lies over the next one
        dx = repeat(canvas.x + (row % 2) * step_x / 2, step_x)
        dy = canvas.y - row * step_y
        outline = 1.75 * step_y * (1 - 0.5 * np.abs(dx / (step_x / 2)) ** 2)
        inside = (dy >= 0) & (dy < outline)
        here = 1.5 * (dy / (1.75 * step_y)) - 0.9 * (np.abs(dx) / step_x) ** 2 * 2
        height = np.where(inside, here, height)
        shade = np.where(inside, np.clip(1 - (outline - dy) / 2.2, 0, 1), shade)
    paint = mix(fill(canvas, tone) * (1 + 0.12 * canvas.noise(5))[..., None], dark, 0.75 * shade)
    return Relief(paint, height, 0.3)


# --- the surfaces ------------------------------------------------------------------------------


def studded_leather(canvas):
    base = leather(canvas, "#4a3527")
    return with_collars(canvas, studs(canvas, base, "#b9a684", 10.6, 9.6, 2.9), "#6d5a38", 14)


def red_cloth(canvas):
    folds = canvas.noise(2.6, 34) + 0.5 * canvas.noise(1.1, 20)
    weave = np.sin(canvas.x * 4.2) * np.sin(canvas.y * 4.2)
    paint = fill(canvas, "#7c2430") * (1 + 0.22 * folds + 0.05 * weave)[..., None]
    paint = mix(paint, "#2f1115", 0.5 * smooth_step(canvas.noise(12, 18), 0.2, 1.2))
    return with_collars(canvas, Relief(paint, 1.6 * folds + 0.12 * weave, 0.05), "#39424a", 26, "cord", 0.1)


def green_cloth(canvas):
    folds = canvas.noise(2.4, 30) + 0.5 * canvas.noise(1.0, 18)
    weave = np.sin(canvas.x * 4.2) * np.sin(canvas.y * 4.2)
    paint = fill(canvas, "#44553a") * (1 + 0.22 * folds + 0.05 * weave)[..., None]
    paint = mix(paint, "#1c2317", 0.5 * smooth_step(canvas.noise(12, 18), 0.2, 1.2))
    return with_collars(canvas, Relief(paint, 1.6 * folds + 0.12 * weave, 0.05), "#7a6038", 20, "cord", 0.12)


def bronze_filigree(canvas):
    """Rows of rosettes with eight petals."""
    step = canvas.width / 2
    height, inside_any = canvas.flat(), canvas.flat()
    for shift, size in ((0, 1.0), (step / 2, 0.62)):
        dx, dy = repeat(canvas.x + shift, step), repeat(canvas.y + shift, step)
        radius, angle = np.hypot(dx, dy) / size, np.arctan2(dy, dx)
        petals = 9.5 + 3.2 * np.cos(angle * 8)
        flower = smooth_step(petals - radius, -0.6, 1.2)
        veins = 0.7 * np.abs(np.cos(angle * 4)) * smooth_step(radius, 3, 6)
        bloom = flower * (1.9 - veins) + 1.3 * round_bar(radius, 3.4) - 1.1 * line(radius - 4.4, 0.6)
        height = np.maximum(height, bloom)
        inside_any = np.maximum(inside_any, flower)
    ground = 0.35 * canvas.noise(0.9)
    paint = mix(fill(canvas, "#3d2718"), "#b0804f", 0.2 + 0.8 * inside_any)
    paint = paint * (1 + 0.12 * canvas.noise(5))[..., None]
    return with_collars(canvas, Relief(paint, height + ground, 0.6), "#a4774a", 14)


def dark_wool(canvas):
    strands = canvas.noise(0.7, 3.2) + 0.7 * canvas.noise(1.6, 2.4)
    paint = fill(canvas, "#3b3a2c") * (1 + 0.42 * strands + 0.2 * canvas.noise(6))[..., None]
    paint = mix(paint, "#77704f", smooth_step(canvas.noise(0.6, 3), 0.9, 1.5))
    return with_collars(canvas, Relief(paint, 1.5 * strands, 0.03), "#8b8878", 13, "cord", 0.25)


def grey_fur(canvas):
    strands = canvas.noise(0.55, 5.5) + 0.8 * canvas.noise(1.4, 7)
    paint = fill(canvas, "#625a4f") * (1 + 0.3 * strands + 0.2 * canvas.noise(9))[..., None]
    paint = mix(paint, "#a89f8d", smooth_step(canvas.noise(0.5, 6), 0.8, 1.6))
    return with_collars(canvas, Relief(paint, 0.9 * strands, 0.03), "#4a3526", 18, "cord", 0.12)


def diamond_bands(canvas):
    """Dark leather with inlaid bands of bone diamonds."""
    base = leather(canvas, "#302b24")
    step = canvas.height / 4
    from_band = repeat(canvas.y, step)
    on_band = line(from_band, 11)
    diamond = np.abs(repeat(canvas.x, canvas.width / 2)) / 13.5 + np.abs(from_band) / 8.2
    bone = 1 - smooth_step(diamond, 0.8, 0.92)
    heart = 1 - smooth_step(diamond, 0.36, 0.46)
    paint = mix(mix(fill(canvas, "#6b5228"), "#cdbf9d", bone), "#7e2a1f", heart)
    paint = paint * (1 + 0.1 * canvas.noise(1.5))[..., None]
    height = 1.6 + 0.8 * bone - 0.5 * heart + 1.3 * round_bar(np.abs(from_band) - 9.6, 1.5)
    result = Relief(mix(base.colour, paint, on_band), base.height * (1 - on_band) + height * on_band, 0.3)
    return with_collars(canvas, result, "#8f7a4c", 9, "plain")


def silver_green_wire(canvas):
    return with_collars(canvas, wire(canvas, "#9aa38a", 4.6, "#5f7c5c"), "#6f8f94", 15, "cord", 0.6)


def steel_wire(canvas):
    return with_collars(canvas, wire(canvas, "#8f939a", 4.2), "#5b5f66", 14, "rings", 0.8)


def gold_wire(canvas):
    return with_collars(canvas, wire(canvas, "#b58b3c", 4.4, "#7b5423"), "#c19a4a", 14, "rings", 0.8)


def red_lattice(canvas):
    base = leather(canvas, "#6e1d12", 0.4)
    bands = crossed_bands(canvas, base, "#b5442a", 24, 3.1, 1.7, 0.25)
    return with_collars(canvas, bands, "#7a2f1d", 12, "rings", 0.35)


def black_lattice(canvas):
    base = leather(canvas, "#4b4238", 0.4)
    bands = crossed_bands(canvas, base, "#24201c", 32, 7.2, 1.9, 0.3)
    return with_collars(canvas, bands, "#6b6e73", 13, "rings", 0.7)


def ochre_hide(canvas):
    """Rubbed hide with tufts of hair left at both ends."""
    base = leather(canvas, "#86682f", 0.5)
    from_end = np.minimum(canvas.y, canvas.height - canvas.y)
    hair_line = 46 + 12 * canvas.noise(2.2, 90)
    hairy = 1 - smooth_step(from_end, hair_line - 5, hair_line + 5)
    strands = canvas.noise(0.6, 7) + 0.6 * canvas.noise(1.4, 9)
    hair = fill(canvas, "#a58d5c") * (1 + 0.5 * strands)[..., None]
    result = Relief(mix(base.colour, hair, hairy), base.height + hairy * (0.8 + 1.6 * strands), 0.08)
    return with_collars(canvas, result, "#53391f", 9, "cord", 0.12)


def golden_braid(canvas):
    base = Relief(fill(canvas, "#2a1b0d"), canvas.flat())
    bands = crossed_bands(canvas, base, "#c99a3a", 16, 4.6, 2.4, 0.6)
    return with_collars(canvas, bands, "#6e4a1d", 14, "cord", 0.4)


def bronze_lacing(canvas):
    base = leather(canvas, "#5b4522", 0.5)
    bands = crossed_bands(canvas, base, "#b39350", 32, 2.0, 1.6, 0.45)
    return with_collars(canvas, bands, "#a58443", 20)


def white_cord(canvas):
    """Pale yarn laid lengthwise, held by golden caps."""
    strands = round_bar(repeat(canvas.x + 0.6 * canvas.noise(6, 30), 4.0), 2)
    paint = fill(canvas, "#c6c1b4") * (1 + 0.07 * canvas.noise(1, 8))[..., None]
    paint = mix(paint, "#8d8371", 0.6 * smooth_step(canvas.noise(7, 24), 0.1, 1.2))
    return with_collars(canvas, Relief(paint, 1.4 * strands, 0.15), "#b98e35", 24, "rings", 0.7)


def brown_leather(canvas):
    """Leather with a stitched seam."""
    base = leather(canvas, "#7d543c", 0.45)
    from_seam = canvas.x - canvas.width / 2
    groove = line(from_seam, 0.8, 1.2)
    stitch = line(repeat(canvas.y + 0.6 * from_seam, 7), 1.0) * line(np.abs(from_seam) - 2.2, 2.0)
    height = base.height - 1.6 * groove + 1.3 * stitch
    result = Relief(mix(base.colour * (1 - 0.5 * groove)[..., None], "#c2a57d", 0.9 * stitch), height, 0.22)
    return with_collars(canvas, result, "#54331f", 17, "cord", 0.2)


def black_leather(canvas):
    """A strip of leather wound in a spiral, each turn over the last one."""
    base = leather(canvas, "#34302e", 0.55)
    position = canvas.y + 0.22 * canvas.x
    turn = (position % 17.3) / 17.3
    height = base.height * 0.8 + 2.0 * turn
    paint = base.colour * (0.75 + 0.45 * smooth_step(turn, 0.1, 0.95))[..., None]
    return with_collars(canvas, Relief(paint, height, 0.35), "#686c72", 13, "rings", 0.75)


def tan_spiral(canvas):
    base = leather(canvas, "#8a6a47", 0.5)
    position = canvas.y - 0.3 * canvas.x
    turn = (position % 21.4) / 21.4
    stitch = line(repeat(canvas.x, 5), 1.1) * line((position % 21.4) - 17.6, 0.8)
    paint = base.colour * (0.72 + 0.45 * smooth_step(turn, 0.08, 0.95))[..., None]
    result = Relief(mix(paint, "#d2bd94", 0.9 * stitch), base.height + 2.1 * turn + 0.6 * stitch, 0.2)
    return with_collars(canvas, result, "#5a3a22", 12, "cord", 0.2)


def ribbed_cord(canvas):
    return with_collars(canvas, cord(canvas, "#96786a", 6.2, 0.04), "#4e3d35", 13, "cord", 0.15)


def blue_wrap(canvas):
    return with_collars(canvas, cord(canvas, "#357184", 5.4, 0.03), "#2a3a40", 12, "cord", 0.2)


def hemp_rope(canvas):
    return cord(canvas, "#a08a5e", 11, 0.12, 2.6, 0.45)


def snake_skin(canvas):
    base = scales(canvas, "#6f7a4c", "#20240f", 10.7, 8)
    zigzag = np.abs(repeat(canvas.y, 32)) / 1.6 + np.abs(canvas.x - canvas.width / 2) * 0.55
    pattern = line(zigzag - 13, 4.5, 3)
    return with_collars(
        canvas, Relief(mix(base.colour, base.colour * 0.4, pattern), base.height, 0.4), "#8a6b35", 13
    )


def lizard_scales(canvas):
    return with_collars(canvas, scales(canvas, "#85503a", "#25120c", 16, 11), "#5c6067", 13, "rings", 0.7)


def bone_plates(canvas):
    """Carved bone with rings cut into it and dark cracks."""
    cracks = smooth_step(canvas.noise(0.6, 16), 0.95, 1.4)
    paint = fill(canvas, "#c5b492") * (1 + 0.1 * canvas.noise(8) + 0.05 * canvas.noise(0.6, 6))[..., None]
    from_ring = repeat(canvas.y, canvas.height / 6)
    cuts = line(np.abs(from_ring) - 2.4, 0.8, 1.2)
    paint = mix(paint, "#4a3721", np.clip(0.75 * cracks + 0.8 * cuts, 0, 1))
    height = 1.4 * round_bar(repeat(canvas.y + canvas.height / 12, canvas.height / 6), 18) - 1.3 * cuts - cracks
    return with_collars(canvas, Relief(paint, height, 0.35), "#5a4b38", 10, "plain", 0.3)


def dark_wood(canvas):
    return with_collars(canvas, wood(canvas, "#7a4e31", "#2c1810"), "#7d858c", 13, "plain", 0.7)


def red_wood(canvas):
    return wood(canvas, "#a2502c", "#3a1409")


def pale_wood(canvas):
    return wood(canvas, "#a98c70", "#5a4031", 0.8)


def riveted_oak(canvas):
    base = wood(canvas, "#8d6a42", "#3b2614")
    from_rivet = np.hypot(canvas.x - canvas.width / 2, repeat(canvas.y, canvas.height / 3))
    plate, rivet = line(from_rivet, 7.5), round_bar(from_rivet, 4.6)
    paint = mix(base.colour * (1 - 0.45 * line(from_rivet, 9.5, 3))[..., None], "#8b8f94", plate)
    result = Relief(paint, base.height * (1 - plate) + plate * (1.2 + 1.9 * rivet), 0.2 + 0.6 * plate)
    return with_collars(canvas, result, "#70757c", 12, "plain", 0.75)


SURFACES = {
    "studded leather": studded_leather,
    "red cloth": red_cloth,
    "green cloth": green_cloth,
    "bronze filigree": bronze_filigree,
    "dark wool": dark_wool,
    "grey fur": grey_fur,
    "diamond bands": diamond_bands,
    "silver-green wire": silver_green_wire,
    "steel wire": steel_wire,
    "gold wire": gold_wire,
    "red lattice": red_lattice,
    "black lattice": black_lattice,
    "ochre hide": ochre_hide,
    "golden braid": golden_braid,
    "bronze lacing": bronze_lacing,
    "white cord": white_cord,
    "brown leather": brown_leather,
    "black leather": black_leather,
    "tan spiral": tan_spiral,
    "ribbed cord": ribbed_cord,
    "blue wrap": blue_wrap,
    "hemp rope": hemp_rope,
    "snake skin": snake_skin,
    "lizard scales": lizard_scales,
    "bone plates": bone_plates,
    "dark wood": dark_wood,
    "red wood": red_wood,
    "pale wood": pale_wood,
    "riveted oak": riveted_oak,
}
