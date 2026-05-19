from __future__ import annotations

from datetime import date

from backend.app.state import ACADEMIC_NOTICE, MedicalState
from backend.app.services.llm import generate_final_report_with_llama
from backend.app.tools.mcp_client import get_academic_safety_notice, get_red_flags


def report_agent_node(state: MedicalState) -> MedicalState:
    patient = state.get("patient", {})
    physician = state.get("physician_treatment", {})
    red_flags = ", ".join(get_red_flags())
    notice = get_academic_safety_notice()
    final_report = f"""# Rapport d'orientation clinique

Date: {date.today().isoformat()}
Thread ID: {state.get("thread_id")}
Patient: {patient.get("first_name", "Patient")} - {patient.get("age", "age non renseigne")} ans
Statut: Complete

## Synthese clinique
{state.get("diagnostic_summary", "")}

## Recommandation intermediaire prudente
{chr(10).join(f"- {item}" for item in state.get("interim_care", []))}

## Validation medecin
Traitement propose: {physician.get("treatment", "")}

Conduite a tenir: {physician.get("plan", "")}

Notes: {physician.get("notes", "")}

## Signaux d'alerte rappeles par l'outil MCP
{red_flags}

## Mention obligatoire
{notice}
Ce rapport est produit dans le cadre d'un exercice academique et ne constitue pas un diagnostic medical.
"""
    state["final_report"] = generate_final_report_with_llama(state, final_report)
    state["next"] = "end"
    state["status"] = "completed"
    state["messages"] = [
        *state.get("messages", []),
        {"role": "report_agent", "content": final_report},
    ]
    return state
