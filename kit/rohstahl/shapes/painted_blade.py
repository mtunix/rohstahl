"""A blade of the kit that has a texture painted just for it. Its shape is in builder/forged/parts.json."""

import json
from dataclasses import dataclass
from functools import cached_property

from .. import paths
from ..mesh import Mesh


@dataclass(frozen=True)
class PaintedBlade:
    name: str
    length_scale: float = 1

    @cached_property
    def _part(self) -> dict:
        parts = json.loads(paths.BUILDER_FORGED.read_text(encoding="utf-8"))
        return next(blade for blade in parts["blades"] if blade["name"] == self.name)

    @property
    def sheet(self) -> str:
        return self._part["own"]["sheet"]

    @property
    def length(self) -> float:
        return self._part["length"] * self.length_scale

    def resized(self, length: float) -> "PaintedBlade":
        """The same blade longer or shorter. Width and thickness change less than the length."""
        return PaintedBlade(self.name, length / self._part["length"])

    def add_to(self, mesh: Mesh):
        scale = self.length_scale
        mesh.add_painted(self._part["mesh"]["all"], stretch=(scale, scale**0.5, scale**0.25))
