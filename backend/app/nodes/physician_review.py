from __future__ import annotations

from backend.app.state import MedicalState


def physician_review_node(state: MedicalState) -> MedicalState:
    if state.get("physician_treatment", {}).get("validated"):
        state["next"] = "supervisor"
        state["status"] = "physician_validated"
    else:
        state["next"] = "physician_review"
        state["status"] = "awaiting_physician"
    return state

