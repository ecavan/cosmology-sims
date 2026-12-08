"""Moved to the main API after B4.3 passed (2026-12-08): use Gravity(cosmo, ..., mg=...) and
cosmosims.modified_gravity.linear_growth. Kept as an alias for scripts written against the experimental module."""
from __future__ import annotations

from ..gravity import Gravity
from ..modified_gravity import linear_growth  # noqa: F401


class ModifiedGravity(Gravity):
    def __init__(self, cosmo, mg: tuple, **kw):
        super().__init__(cosmo, mg=mg, **kw)
