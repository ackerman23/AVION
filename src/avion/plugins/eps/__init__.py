"""Electrical power subsystem extension boundary.

The initial EPS reference use case belongs here so the reusable AVION core
does not depend on battery, panel, or power-system semantics.
"""

PLUGIN_ID = "eps"

from avion.plugins.eps.birds import BIRDSWorkbookAdapter, BirdsQualityReport

__all__ = ["BIRDSWorkbookAdapter", "BirdsQualityReport", "PLUGIN_ID"]
