from __future__ import annotations

from backend.app.state import MedicalState


def supervisor_node(state: MedicalState) -> MedicalState:
    if state.get("final_report"):
        state["next"] = "end"
        state["status"] = "completed"
    elif state.get("physician_treatment", {}).get("validated"):
        state["next"] = "report_agent"
        state["status"] = "generating_report"
    elif state.get("diagnostic_summary") and state.get("interim_care"):
        state["next"] = "physician_review"
        state["status"] = "awaiting_physician"
    else:
        state["next"] = "diagnostic_agent"
        state["status"] = "diagnostic_active"
    return state


def route_from_supervisor(state: MedicalState) -> str:
    return state.get("next", "diagnostic_agent")

