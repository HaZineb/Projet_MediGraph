from __future__ import annotations

from mcp.server.fastmcp import FastMCP


mcp = FastMCP("medigraph-academic-tools")


@mcp.tool()
def academic_safety_notice() -> str:
    """Return the mandatory academic safety notice."""
    return "Ce système ne remplace pas une consultation médicale."


@mcp.tool()
def clinical_red_flags() -> list[str]:
    """Return simulated red flags for academic orientation only."""
    return [
        "Détresse respiratoire",
        "Douleur thoracique intense ou persistante",
        "Confusion ou malaise sévère",
        "Fièvre élevée persistante",
    ]


if __name__ == "__main__":
    mcp.run()

