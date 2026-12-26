#!/usr/bin/env python3
"""Checks the pack, updates its README files and zips it for a release.

    python3 kit/build_release.py

writes dist/Rohstahl-<version>.zip. The version is in the file VERSION.
"""

import re
import sys
import zipfile
from pathlib import Path

sys.dont_write_bytecode = True

from rohstahl import paths
from rohstahl.item_scripts import GAMES
from rohstahl.forged_swords import load_all_swords
from rohstahl.swords import Sword

IGNORED = ("ITMELEEREST.TGA", ".blend1")  # an original texture you may have added, and backups
PRIVATE_FOLDER = re.compile(rb"/home/|/Users/|[A-Z]:\\Users\\")


def main():
    version = paths.VERSION_FILE.read_text().strip()
    swords = load_all_swords()
    write_readmes(swords, version)

    files = sorted(file for file in paths.PACK.rglob("*") if file.is_file() and not file.name.endswith(IGNORED))
    problems = find_problems(swords, files)
    if problems:
        sys.exit("\n".join(problems))

    archive = write_zip(files, f"Rohstahl-{version}")
    print(f"Done: {archive} ({archive.stat().st_size // 1024} KB, {len(files)} files)")


def write_readmes(swords: list[Sword], version: str):
    german_rows = [("Name (DE)", "Name (EN)", "Datei", "cm", "Dreiecke")]
    english_rows = [("Name (EN)", "Name (DE)", "File", "cm", "Triangles")]
    for sword in swords:
        mesh = sword.build()
        details = (sword.item_name, f"{mesh.length:.0f}", str(len(mesh.triangles)))
        german_rows.append((sword.german_name, sword.name, *details))
        english_rows.append((sword.name, sword.german_name, *details))

    for file_name, rows in (("README_DE.txt", german_rows), ("README_EN.txt", english_rows)):
        text = (paths.README_TEMPLATES / file_name).read_text(encoding="utf-8")
        text = text.replace("{TABLE}", format_table(rows)).replace("{VERSION}", version)
        (paths.PACK / file_name).write_text(text, encoding="utf-8-sig", newline="\r\n")


def format_table(rows: list[tuple[str, ...]]) -> str:
    """Lines up the columns. The first three are text, the others are numbers."""
    widths = [max(len(cell) for cell in column) for column in zip(*rows)]
    lines = []
    for row in rows:
        cells = [
            cell.ljust(width) if i < 3 else cell.rjust(width) for i, (cell, width) in enumerate(zip(row, widths))
        ]
        lines.append("  ".join(cells))
    return "\n".join(lines)


def find_problems(swords: list[Sword], files: list[Path]) -> list[str]:
    problems = []
    names = {sword.item_name.upper() for sword in swords}

    textures = {f"{triangle.sheet}.TGA" for sword in swords for triangle in sword.build().triangles}
    found = {file.name for file in paths.TEXTURES.glob("*.TGA")}
    problems += [f"Textures: {name} is missing" for name in sorted(textures - found - set(IGNORED))]
    problems += [f"Textures: {name} is not on any sword" for name in sorted(found - textures)]

    folders = [(paths.MESHES, "*.3DS")] + [(paths.COMPILED / f"Gothic{game}", "*.MRM") for game in GAMES]
    for folder, pattern in folders:
        found = {file.stem.upper() for file in folder.glob(pattern)}
        problems += [f"{folder.name}: {name} is missing" for name in sorted(names - found)]
        problems += [f"{folder.name}: {name} does not belong to any sword" for name in sorted(found - names)]

    for file in files:
        if PRIVATE_FOLDER.search(file.read_bytes()):
            problems.append(f"{file.name} contains the name of a private folder")
    return problems


def write_zip(files: list[Path], name: str) -> Path:
    paths.RELEASES.mkdir(exist_ok=True)
    archive = paths.RELEASES / f"{name}.zip"
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as opened:
        for file in files:
            opened.write(file, Path(name) / file.relative_to(paths.PACK))
    return archive


if __name__ == "__main__":
    main()
