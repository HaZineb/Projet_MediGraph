import React from "react";

const AGENTS = [
  ["Supervisor", "supervisor"],
  ["Diagnostic Agent", "diagnostic"],
  ["Physician Review", "physician"],
  ["Report Agent", "report"],
];

function statusFor(agent, state) {
  const status = state?.status || "created";
  if (status === "completed") return agent === "physician" ? "Validé" : "Terminé";
  if (agent === "supervisor") return status === "created" ? "En attente" : "Terminé";
  if (agent === "diagnostic") {
    if (["awaiting_patient", "diagnostic_active"].includes(status)) return "Actif";
    if (["awaiting_physician", "generating_report", "completed"].includes(status)) return "Terminé";
  }
  if (agent === "physician") {
    if (status === "awaiting_physician") return "En attente";
    if (["generating_report", "completed"].includes(status)) return "Validé";
  }
  if (agent === "report") return status === "completed" ? "Terminé" : "Inactif";
  return "Inactif";
}

export function StatusCard({ state, title = "STATUT DU WORKFLOW" }) {
  return (
    <aside className="panel statusPanel">
      <h2>{title}</h2>
      {AGENTS.map(([label, key]) => {
        const value = statusFor(key, state);
        const active = ["Actif", "En attente", "Validé", "Terminé"].includes(value);
        return (
          <div className="agentRow" key={key}>
            <i className={active ? "dot activeDot" : "dot"} />
            <strong>{label}</strong>
            <span className={`badge ${value === "Inactif" ? "muted" : ""}`}>{value}</span>
          </div>
        );
      })}
    </aside>
  );
}
