from __future__ import annotations

from typing import Any, Literal, TypedDict


ACADEMIC_NOTICE = "Ce système ne remplace pas une consultation médicale."


WorkflowStep = Literal[
    "supervisor",
    "diagnostic_agent",
    "physician_review",
    "report_agent",
    "end",
]


class PatientProfile(TypedDict, total=False):
    first_name: str
    age: str
    sex: str
    known_history: str
    consultation_reason: str
    symptom_duration: str


class QuestionAnswer(TypedDict):
    question: str
    answer: str


class PhysicianReview(TypedDict, total=False):
    treatment: str
    plan: str
    notes: str
    validated: bool


class MedicalState(TypedDict, total=False):
    messages: list[dict[str, Any]]
    next: WorkflowStep
    question_count: int
    interim_care: list[str]
    diagnostic_summary: str
    physician_treatment: PhysicianReview
    final_report: str
    patient: PatientProfile
    qa_pairs: list[QuestionAnswer]
    current_question: str
    status: str
    thread_id: str
    academic_notice: str


def initial_state(thread_id: str, patient: PatientProfile) -> MedicalState:
    return {
        "messages": [],
        "next": "supervisor",
        "question_count": 0,
        "interim_care": [],
        "diagnostic_summary": "",
        "physician_treatment": {},
        "final_report": "",
        "patient": patient,
        "qa_pairs": [],
        "current_question": "",
        "status": "created",
        "thread_id": thread_id,
        "academic_notice": ACADEMIC_NOTICE,
    }

