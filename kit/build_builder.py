#!/usr/bin/env python3
"""Puts the sword builder together: one web page that works without a server.

    python3 kit/build_builder.py

writes builder/index.html from builder/source, builder/textures and the part lists of the kit.

    python3 kit/build_builder.py --game-texture ITMELEEREST.TGA --output my_builder.html

also shows the hilts as in the pack, with the texture from your own game. Do not pass that page on:
the texture belongs to THQ Nordic. With --high-res-game-texture and the file from build_upscaled_textures.py
the hilts get sharper in high-res mode, too.
"""

import argparse
import base64
import json
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True

from rohstahl import paths
from rohstahl.builder_data import collect
from rohstahl.pictures import png_from_tga
from rohstahl.textures import BLADES_SHEET, FITTINGS_SHEET

MODULES = [
    "german.js", "german_names.js", "language.js", "bytes.js", "sword.js", "model_file.js", "item_script.js",
    "zip_file.js", "texture_file.js", "link.js", "collection.js", "readme.js", "package.js", "converted_model.js",
    "converted_texture.js", "game_archive.js", "player_mod.js", "panels.js",
    "textures.js", "viewer.js", "webgl_painter.js", "software_painter.js", "acceleration.js", "main.js",
]
TEXTURES_LOADED = 0.6  # how far the loading screen is after the classic textures


def main():
    options = read_options()
    source = paths.BUILDER_SOURCE
    data = collect(with_game_texture=options.game_texture is not None)
    sheets = {name: as_picture(picture_of(name, options)) for name in data["sheets"]}
    high_res_sheets = {
        name: as_picture(high_res_picture_of(name, options))
        for name in data["sheets"]
        if name != FITTINGS_SHEET or options.high_res_game_texture
    }

    code = "\n".join(without_modules((source / name).read_text(encoding="utf-8")) for name in MODULES)
    scripts = [f"const DATA = {to_script(data)};\nconst SHEET_IMAGES = {{}};\nconst HIGH_RES_SHEET_IMAGES = {{}};"]
    scripts += write_sheets("SHEET_IMAGES", sheets, shows_progress=True)
    scripts.append(code)
    scripts += write_sheets("HIGH_RES_SHEET_IMAGES", high_res_sheets, shows_progress=False)

    font = as_address((source / "font" / "heading.woff2").read_bytes(), "font/woff2")
    style = (source / "style.css").read_text(encoding="utf-8").replace("FONT", font)

    page = (source / "page.html").read_text(encoding="utf-8")
    page = page.replace("/* STYLE */", style).replace("HOMEPAGE", options.homepage)
    page = page.replace("LOADING_PICTURE", as_address((source / "loading.webp").read_bytes(), "image/webp"))
    page = page.replace("ICON", as_address((source / "icon.png").read_bytes(), "image/png"))
    page = page.replace("/* LOADING */", (source / "loading.js").read_text(encoding="utf-8"))
    page = page.replace("/* SCRIPT */", "\n</script>\n<script>\n".join(scripts))
    options.output.write_text(page, encoding="utf-8")
    print(f"Done: {options.output} ({options.output.stat().st_size // 1024} KB)")


def write_sheets(variable: str, sheets: dict[str, str], shows_progress: bool) -> list[str]:
    """One script for each sheet: the browser runs each as soon as it has arrived, so the loading screen can move."""
    scripts = []
    total = sum(len(address) for address in sheets.values())
    arrived = 0
    for name, address in sheets.items():
        arrived += len(address)
        script = f'{variable}["{name}"] = "{address}";'
        if shows_progress:
            script += f"\nloading.show({arrived / total * TEXTURES_LOADED:.2f});"
        scripts.append(script)
    return scripts


def read_options() -> argparse.Namespace:
    public_page = paths.BUILDER / "index.html"
    parser = argparse.ArgumentParser(description="Puts the sword builder together.")
    parser.add_argument("--game-texture", type=Path, help="ITMELEEREST.TGA from your own game")
    parser.add_argument("--high-res-game-texture", type=Path, help="the sharper version of it")
    parser.add_argument("--homepage", default="../index.html", help="address of the homepage, from this page")
    parser.add_argument("--output", type=Path, default=public_page, help="where to write the page")
    options = parser.parse_args()
    if options.high_res_game_texture and not options.game_texture:
        parser.error("--high-res-game-texture needs --game-texture")
    if options.game_texture and paths.REPOSITORY in options.output.resolve().parents:
        parser.error("a page with the game texture must not be in this repository, please choose another --output")
    return options


def picture_of(sheet: str, options: argparse.Namespace) -> bytes:
    if sheet == BLADES_SHEET:
        return png_from_tga(paths.TEXTURES / f"{sheet}.TGA")
    if sheet == FITTINGS_SHEET:
        return png_from_tga(options.game_texture)
    return (paths.BUILDER_CLASSIC_TEXTURES / f"{sheet}.webp").read_bytes()


def high_res_picture_of(sheet: str, options: argparse.Namespace) -> bytes:
    if sheet == BLADES_SHEET:
        return (paths.BUILDER_UPSCALED_TEXTURES / f"{sheet}.webp").read_bytes()
    if sheet == FITTINGS_SHEET:
        return png_from_tga(options.high_res_game_texture)
    return (paths.BUILDER_TEXTURES / f"{sheet}.webp").read_bytes()


def as_picture(content: bytes) -> str:
    return as_address(content, "image/png" if content.startswith(b"\x89PNG") else "image/webp")


def as_address(content: bytes, kind: str) -> str:
    """A file as text that can stand in the page itself."""
    return f"data:{kind};base64,{base64.b64encode(content).decode()}"


def to_script(value) -> str:
    return json.dumps(value, separators=(",", ":")).replace("<", "\\u003c")


def without_modules(code: str) -> str:
    """All modules share one script in the page, so `import` and `export` are not needed."""
    code = re.sub(r"^import [^;]*;\n", "", code, flags=re.MULTILINE)
    return re.sub(r"^export ", "", code, flags=re.MULTILINE)


if __name__ == "__main__":
    main()
