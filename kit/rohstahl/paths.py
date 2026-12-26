"""Where the files of this repository are."""

from pathlib import Path

REPOSITORY = Path(__file__).resolve().parent.parent.parent

PACK = REPOSITORY / "pack"
MESHES = PACK / "Meshes"
TEXTURES = PACK / "Textures"
SCRIPTS = PACK / "Scripts"
COMPILED = PACK / "Compiled"
BLENDER_FILES = PACK / "Blender"

README_TEMPLATES = REPOSITORY / "kit" / "templates"
VERSION_FILE = REPOSITORY / "VERSION"
RELEASES = REPOSITORY / "dist"

BUILDER = REPOSITORY / "builder"
BUILDER_SOURCE = BUILDER / "source"
BUILDER_TEXTURES = BUILDER / "textures"
BUILDER_CLASSIC_TEXTURES = BUILDER_TEXTURES / "classic"
BUILDER_UPSCALED_TEXTURES = BUILDER_TEXTURES / "upscaled"
BUILDER_FORGED = BUILDER / "forged" / "parts.json"
BUILDER_STYLES = BUILDER / "styles.toml"
