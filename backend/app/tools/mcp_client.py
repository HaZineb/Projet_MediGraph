from __future__ import annotations

from backend.app.state import ACADEMIC_NOTICE


def get_academic_safety_notice() -> str:
    """MCP-facing safety tool adapter.

    The companion MCP server exposes the same tool. The backend keeps this
    deterministic fallback so the academic demo stays usable without a running
    external process.
    """
    return ACADEMIC_NOTICE


def get_red_flags() -> list[str]:
    return [
        "Détresse respiratoire",
        "Douleur thoracique intense ou persistante",
        "Confusion ou malaise sévère",
        "Fièvre élevée persistante",
    ]

