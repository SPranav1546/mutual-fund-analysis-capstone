"""
Compatibility shim re-exporting Bluestock V2.0 theme and shared UI components.
"""

from __future__ import annotations

from utils.components import (
    MANDATORY_WARNINGS,
    render_amfi_badge,
    render_compact_notice as render_compact_warning,
    render_global_integrity_notice,
    render_primary_kpi as render_kpi_card,
)
from utils.theme import inject_theme

__all__ = [
    "MANDATORY_WARNINGS",
    "inject_theme",
    "render_amfi_badge",
    "render_compact_warning",
    "render_global_integrity_notice",
    "render_kpi_card",
]
