"""The catalogue of parts. Every blade, guard, grip and pommel fits every other."""

from .blades import BLADES
from .grips import GRIPS
from .guards import GUARDS
from .pommels import POMMELS

__all__ = ["BLADES", "GUARDS", "GRIPS", "POMMELS"]
