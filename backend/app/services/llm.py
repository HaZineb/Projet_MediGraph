from __future__ import annotations

import os

from backend.app.state import ACADEMIC_NOTICE, MedicalState


OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2")


def _format_patient_context(state: MedicalState) -> str:
    patient = state.get("patient", {})
    answers = "\n".join(
        f"{index}. Question: {item['question']}\n   Reponse: {item['answer']}"
        for index, item in enumerate(state.get("qa_pairs", []), start=1)
    )
    return f"""
Patient:
- Prenom: {patient.get("first_name", "")}
- Age: {patient.get("age", "")}
- Sexe: {patient.get("sex", "")}
- Antecedents connus: {patient.get("known_history", "")}
- Motif de consultation: {patient.get("consultation_reason", "")}
- Duree des symptomes: {patient.get("symptom_duration", "")}

Questions / reponses:
{answers}
"""


def _invoke_ollama(prompt: str) -> str | None:
    try:
        from langchain_ollama import ChatOllama
    except Exception:
        return None

    try:
        llm = ChatOllama(model=OLLAMA_MODEL, temperature=0.1)
        response = llm.invoke(prompt)
    except Exception:
        return None

    content = getattr(response, "content", response)
    if isinstance(content, str) and content.strip():
        return content.strip()
    return None


def generate_diagnostic_summary_with_llama(state: MedicalState, fallback: str) -> str:
    prompt = f"""
Tu es un agent de synthese clinique dans un projet academique multi-agents.
Tu utilises Ollama avec le modele {OLLAMA_MODEL}.

Regles obligatoires:
- Ne jamais donner de diagnostic definitif.
- Produire une synthese clinique preliminaire prudente.
- Ne pas inventer d'information absente.
- Ne pas saluer le patient et ne pas parler a la premiere personne.
- Ecrire comme une note clinique concise, pas comme un chatbot.
- Terminer exactement par: {ACADEMIC_NOTICE}
- Repondre en francais, en un paragraphe court.

Contexte:
{_format_patient_context(state)}
"""
    return _invoke_ollama(prompt) or fallback


def generate_final_report_with_llama(state: MedicalState, fallback: str) -> str:
    physician = state.get("physician_treatment", {})
    prompt = f"""
Tu es Report Agent dans un projet academique multi-agents.
Tu utilises Ollama avec le modele {OLLAMA_MODEL}.

Regles obligatoires:
- Ne jamais presenter le rapport comme un vrai avis medical.
- Ne jamais fournir de diagnostic definitif.
- Inclure la phrase exacte: {ACADEMIC_NOTICE}
- Mentionner que le rapport est produit dans le cadre d'un exercice academique.
- Ne pas saluer le patient et ne pas parler a la premiere personne.
- Garder un style professionnel, factuel et non conversationnel.
- Garder une structure Markdown avec les sections:
  # Rapport d'orientation clinique
  ## Synthese clinique
  ## Recommandation intermediaire prudente
  ## Validation medecin
  ## Mention obligatoire

Contexte patient:
{_format_patient_context(state)}

Synthese preliminaire:
{state.get("diagnostic_summary", "")}

Recommandations intermediaires:
{chr(10).join(f"- {item}" for item in state.get("interim_care", []))}

Validation medecin:
- Traitement propose: {physician.get("treatment", "")}
- Conduite a tenir: {physician.get("plan", "")}
- Notes: {physician.get("notes", "")}
"""
    return _invoke_ollama(prompt) or fallback
