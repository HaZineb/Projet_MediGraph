from __future__ import annotations

from backend.app.state import ACADEMIC_NOTICE, MedicalState
from backend.app.services.llm import generate_diagnostic_summary_with_llama
from backend.app.tools.care_tools import recommend_interim_care
from backend.app.tools.patient_tools import ask_patient


def _patient_label(state: MedicalState) -> str:
    patient = state.get("patient", {})
    sex = patient.get("sex", "patient")
    age = patient.get("age", "")
    if sex == "male":
        return f"Patient masculin de {age} ans" if age else "Patient masculin"
    if sex == "female":
        return f"Patiente de {age} ans" if age else "Patiente"
    return f"Patient de {age} ans" if age else "Patient"


def build_diagnostic_summary(state: MedicalState) -> str:
    patient = state.get("patient", {})
    reason = patient.get("consultation_reason", "motif non précisé")
    duration = patient.get("symptom_duration", "durée non précisée")
    history = patient.get("known_history") or "sans antécédents connus déclarés"
    answers = " ".join(item["answer"] for item in state.get("qa_pairs", []))
    return (
        f"{_patient_label(state)}, {history}, consultant pour {reason}. "
        f"Durée rapportée: {duration}. Données recueillies lors des cinq questions: {answers}. "
        "Synthèse clinique préliminaire à visée d'orientation, sans diagnostic définitif. "
        f"{ACADEMIC_NOTICE}"
    )


def diagnostic_agent_node(state: MedicalState) -> MedicalState:
    if int(state.get("question_count", 0)) < 5:
        state["current_question"] = ask_patient(state)
        state["status"] = "awaiting_patient"
        state["next"] = "diagnostic_agent"
        state["messages"] = [
            *state.get("messages", []),
            {"role": "diagnostic_agent", "content": state["current_question"]},
        ]
        return state

    fallback_summary = build_diagnostic_summary(state)
    state["diagnostic_summary"] = generate_diagnostic_summary_with_llama(state, fallback_summary)
    state["interim_care"] = recommend_interim_care(state)
    state["current_question"] = ""
    state["next"] = "supervisor"
    state["status"] = "diagnostic_complete"
    state["messages"] = [
        *state.get("messages", []),
        {"role": "diagnostic_agent", "content": state["diagnostic_summary"]},
    ]
    return state
