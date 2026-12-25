#!/usr/bin/env python3
"""Puts the sword builder together: one web page that works without a server.

    python3 kit/build_builder.py

writes builder/index.html from builder/source, builder/textures and the part lists of the kit.
"""

import base64
import json
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True

from newblades import paths
from newblades.builder_data import collect

MODULES = ["sword.js", "model_file.js", "item_script.js", "zip_file.js", "texture_file.js", "viewer.js", "main.js"]


def main():
    source = paths.BUILDER_SOURCE
    data = collect()
    sheets = {name: as_address(paths.BUILDER_TEXTURES / f"{name}.png", "image/png") for name in data["sheets"]}

    script = [f"const DATA = {to_script(data)};", f"const SHEET_IMAGES = {to_script(sheets)};"]
    script += [without_modules((source / name).read_text(encoding="utf-8")) for name in MODULES]
    font = as_address(source / "font" / "heading.woff2", "font/woff2")
    style = (source / "style.css").read_text(encoding="utf-8").replace("FONT", font)

    page = (source / "page.html").read_text(encoding="utf-8")
    page = page.replace("/* STYLE */", style).replace("/* SCRIPT */", "\n".join(script))
    file = paths.BUILDER / "index.html"
    file.write_text(page, encoding="utf-8")
    print(f"Done: {file} ({file.stat().st_size // 1024} KB)")


def as_address(file: Path, kind: str) -> str:
    """A file as text that can stand in the page itself."""
    return f"data:{kind};base64,{base64.b64encode(file.read_bytes()).decode()}"


def to_script(value) -> str:
    return json.dumps(value, separators=(",", ":")).replace("<", "\\u003c")


def without_modules(code: str) -> str:
    """All modules share one script in the page, so `import` and `export` are not needed."""
    code = re.sub(r"^import [^;]*;\n", "", code, flags=re.MULTILINE)
    return re.sub(r"^export ", "", code, flags=re.MULTILINE)


if __name__ == "__main__":
    main()
