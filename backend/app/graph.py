from __future__ import annotations

from typing import Any

from backend.app.nodes.diagnostic_agent import diagnostic_agent_node
from backend.app.nodes.physician_review import physician_review_node
from backend.app.nodes.report_agent import report_agent_node
from backend.app.nodes.supervisor import route_from_supervisor, supervisor_node
from backend.app.state import MedicalState


def build_graph() -> Any:
    """Build the LangGraph workflow used by the API and LangGraph Studio."""
    from langgraph.graph import END, START, StateGraph

    workflow = StateGraph(MedicalState)
    workflow.add_node("supervisor", supervisor_node)
    workflow.add_node("diagnostic_agent", diagnostic_agent_node)
    workflow.add_node("physician_review", physician_review_node)
    workflow.add_node("report_agent", report_agent_node)

    workflow.add_edge(START, "supervisor")
    workflow.add_conditional_edges(
        "supervisor",
        route_from_supervisor,
        {
            "diagnostic_agent": "diagnostic_agent",
            "physician_review": "physician_review",
            "report_agent": "report_agent",
            "end": END,
        },
    )
    workflow.add_conditional_edges(
        "diagnostic_agent",
        lambda state: "supervisor" if state.get("status") == "diagnostic_complete" else END,
        {"supervisor": "supervisor", END: END},
    )
    workflow.add_conditional_edges(
        "physician_review",
        lambda state: "supervisor" if state.get("status") == "physician_validated" else END,
        {"supervisor": "supervisor", END: END},
    )
    workflow.add_edge("report_agent", END)
    return workflow.compile(interrupt_before=["physician_review"])


graph = build_graph()

