from __future__ import annotations

from backend.app.state import ACADEMIC_NOTICE, MedicalState


def recommend_interim_care(state: MedicalState) -> list[str]:
    """Generate cautious, non-definitive interim care guidance."""
    answers = " ".join(item["answer"].lower() for item in state.get("qa_pairs", []))
    care = [
        "Repos et limitation des efforts physiques intenses.",
        "Hydratation suffisante, sauf contre-indication connue.",
        "Surveillance régulière de la température et de l'évolution des symptômes.",
    ]
    if any(token in answers for token in ["dyspnée", "essoufflement", "respiratoire"]):
        care.append("Consulter rapidement en cas d'essoufflement au repos ou d'aggravation respiratoire.")
    if any(token in answers for token in ["39", "40", "frisson", "fièvre"]):
        care.append("Demander un avis médical en cas de fièvre élevée persistante ou de dégradation de l'état général.")
    care.append(ACADEMIC_NOTICE)
    return care

