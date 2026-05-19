from __future__ import annotations

from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from backend.app.graph import graph
from backend.app.services.session_store import store
from backend.app.state import ACADEMIC_NOTICE, MedicalState, PatientProfile
from backend.app.tools.patient_tools import record_patient_answer


class PatientPayload(BaseModel):
    first_name: str = ""
    age: str = ""
    sex: str = ""
    known_history: str = ""
    consultation_reason: str = ""
    symptom_duration: str = ""


class StartPayload(BaseModel):
    patient: PatientPayload


class ResumePayload(BaseModel):
    thread_id: str
    answer: str | None = None
    physician_treatment: str | None = None
    physician_plan: str | None = None
    physician_notes: str | None = None
    physician_validated: bool = False


app = FastAPI(
    title="MediGraph Academic API",
    description=f"Academic multi-agent clinical orientation demo. {ACADEMIC_NOTICE}",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def _invoke_until_pause(state: MedicalState) -> MedicalState:
    result = graph.invoke(state, config={"configurable": {"thread_id": state["thread_id"]}})
    return store.save(result)


def _public_state(state: MedicalState) -> dict[str, Any]:
    return {**state, "academic_notice": ACADEMIC_NOTICE}


@app.post("/sessions/start")
def create_session(payload: StartPayload | None = None) -> dict[str, Any]:
    patient: PatientProfile = payload.patient.model_dump() if payload else {}
    state = store.create(patient)
    return _public_state(state)


@app.post("/consultation/start")
def start_consultation(payload: StartPayload) -> dict[str, Any]:
    state = store.create(payload.patient.model_dump())
    state = _invoke_until_pause(state)
    return _public_state(state)


@app.post("/consultation/resume")
def resume_consultation(payload: ResumePayload) -> dict[str, Any]:
    try:
        state = store.get(payload.thread_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="Session introuvable") from exc

    if state.get("status") == "awaiting_patient":
        if not payload.answer:
            raise HTTPException(status_code=400, detail="Une reponse patient est requise")
        state = record_patient_answer(state, payload.answer)
        state["next"] = "supervisor"
        state = _invoke_until_pause(state)
        return _public_state(state)

    if state.get("status") == "awaiting_physician":
        if not payload.physician_validated:
            raise HTTPException(status_code=400, detail="La validation medecin est requise")
        state["physician_treatment"] = {
            "treatment": payload.physician_treatment or "",
            "plan": payload.physician_plan or "",
            "notes": payload.physician_notes or "",
            "validated": True,
        }
        state["next"] = "supervisor"
        state = store.save(state)
        state = _invoke_until_pause(state)
        return _public_state(state)

    return _public_state(state)


@app.get("/consultation/{thread_id}")
def get_consultation(thread_id: str) -> dict[str, Any]:
    try:
        return _public_state(store.get(thread_id))
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="Session introuvable") from exc


@app.get("/consultation/{thread_id}/report")
def get_report(thread_id: str) -> dict[str, Any]:
    try:
        state = store.get(thread_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="Session introuvable") from exc
    if not state.get("final_report"):
        raise HTTPException(status_code=404, detail="Rapport final non disponible")
    return {"thread_id": thread_id, "final_report": state["final_report"], "academic_notice": ACADEMIC_NOTICE}
