from __future__ import annotations

from backend.app.state import MedicalState


QUESTION_BANK = [
    "Pouvez-vous décrire précisément la localisation et le type de douleur ressentie ?",
    "Avez-vous de la fièvre ? Si oui, depuis combien de jours et à quelle température ?",
    "Observez-vous des difficultés respiratoires ou un essoufflement au repos ?",
    "Avez-vous pris des médicaments récemment ? Des traitements en cours ?",
    "Avez-vous remarqué des signes d'aggravation comme malaise, douleur intense, confusion ou cyanose ?",
]


def ask_patient(state: MedicalState) -> str:
    """Return the next required patient question.

    The project specification requires exactly five successive questions.
    """
    index = int(state.get("question_count", 0))
    if index >= len(QUESTION_BANK):
        return ""
    return QUESTION_BANK[index]


def record_patient_answer(state: MedicalState, answer: str) -> MedicalState:
    question = state.get("current_question") or ask_patient(state)
    qa_pairs = list(state.get("qa_pairs", []))
    qa_pairs.append({"question": question, "answer": answer.strip()})
    state["qa_pairs"] = qa_pairs
    state["question_count"] = len(qa_pairs)
    state["messages"] = [
        *state.get("messages", []),
        {"role": "patient", "content": answer.strip()},
    ]
    return state

