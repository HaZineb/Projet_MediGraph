from __future__ import annotations

from copy import deepcopy
from uuid import uuid4

from backend.app.state import MedicalState, PatientProfile, initial_state


class SessionStore:
    def __init__(self) -> None:
        self._sessions: dict[str, MedicalState] = {}

    def create(self, patient: PatientProfile | None = None) -> MedicalState:
        thread_id = uuid4().hex[:8]
        state = initial_state(thread_id, patient or {})
        self._sessions[thread_id] = state
        return deepcopy(state)

    def get(self, thread_id: str) -> MedicalState:
        if thread_id not in self._sessions:
            raise KeyError(thread_id)
        return deepcopy(self._sessions[thread_id])

    def save(self, state: MedicalState) -> MedicalState:
        thread_id = state["thread_id"]
        self._sessions[thread_id] = deepcopy(state)
        return deepcopy(state)


store = SessionStore()

