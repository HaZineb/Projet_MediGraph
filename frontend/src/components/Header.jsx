import React from "react";
import Stethoscope from "lucide-react/dist/esm/icons/stethoscope.js";

const labels = ["Cas patient", "Questions diagnostiques", "Revue médecin", "Rapport final"];

export function Header({ step }) {
  return (
    <header className="topbar">
      <div className="brand">
        <div className="brandIcon"><Stethoscope size={24} /></div>
        <h1>MediGraph — Système d'orientation clinique</h1>
      </div>
      <strong className="academic">Exercice académique · Non destiné à un usage médical réel</strong>
      <nav className="steps" aria-label="Progression">
        {labels.map((label, index) => {
          const number = index + 1;
          const active = number === step;
          const done = number < step;
          return (
            <div className={`step ${active ? "active" : ""} ${done ? "done" : ""}`} key={label}>
              <span>{number}</span>
              <b>{label}</b>
            </div>
          );
        })}
      </nav>
      <div className="progress"><span style={{ width: `${step * 25}%` }} /></div>
    </header>
  );
}
