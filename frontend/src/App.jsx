import React, { useMemo, useState } from "react";
import ArrowLeft from "lucide-react/dist/esm/icons/arrow-left.js";
import ArrowRight from "lucide-react/dist/esm/icons/arrow-right.js";
import ClipboardList from "lucide-react/dist/esm/icons/clipboard-list.js";
import Copy from "lucide-react/dist/esm/icons/copy.js";
import Download from "lucide-react/dist/esm/icons/download.js";
import Droplet from "lucide-react/dist/esm/icons/droplet.js";
import FileText from "lucide-react/dist/esm/icons/file-text.js";
import HeartPulse from "lucide-react/dist/esm/icons/heart-pulse.js";
import Plus from "lucide-react/dist/esm/icons/plus.js";
import Stethoscope from "lucide-react/dist/esm/icons/stethoscope.js";
import TriangleAlert from "lucide-react/dist/esm/icons/triangle-alert.js";
import { Header } from "./components/Header";
import { StatusCard } from "./components/StatusCard";
import { resumeConsultation, startConsultation } from "./lib/api";
import "./styles.css";

const initialPatient = {
  first_name: "",
  age: "",
  sex: "",
  known_history: "",
  consultation_reason: "",
  symptom_duration: "",
};

function stepFromState(state, forcedStep) {
  if (forcedStep) return forcedStep;
  if (!state) return 1;
  if (state.status === "completed") return 4;
  if (state.status === "awaiting_physician") return 3;
  if (state.status === "awaiting_patient") return 2;
  return 1;
}

export default function App() {
  const [patient, setPatient] = useState(initialPatient);
  const [state, setState] = useState(null);
  const [forcedStep, setForcedStep] = useState(null);
  const [answer, setAnswer] = useState("");
  const [physician, setPhysician] = useState({ treatment: "", plan: "", notes: "" });
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const step = stepFromState(state, forcedStep);

  async function handleStart() {
    setBusy(true);
    setError("");
    try {
      const next = await startConsultation(patient);
      setState(next);
      setForcedStep(null);
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  async function submitAnswer() {
    if (!answer.trim()) return;
    setBusy(true);
    setError("");
    try {
      const next = await resumeConsultation({ thread_id: state.thread_id, answer });
      setState(next);
      setForcedStep(null);
      setAnswer("");
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  async function validatePhysician() {
    setBusy(true);
    setError("");
    try {
      const next = await resumeConsultation({
        thread_id: state.thread_id,
        physician_treatment: physician.treatment,
        physician_plan: physician.plan,
        physician_notes: physician.notes,
        physician_validated: true,
      });
      setState(next);
      setForcedStep(null);
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  function handleBackClick(event) {
    const button = event.target.closest("button.secondary");
    if (!button || !button.textContent.includes("Retour")) return;

    if (step === 2) {
      setForcedStep(1);
    } else if (step === 4) {
      setForcedStep(3);
    }
  }

  return (
    <main onClick={handleBackClick}>
      <Header step={step} />
      {error && <div className="error">{error}</div>}
      {step === 1 && <PatientScreen patient={patient} setPatient={setPatient} state={state} onStart={handleStart} busy={busy} />}
      {step === 2 && <QuestionsScreen state={state} answer={answer} setAnswer={setAnswer} onSubmit={submitAnswer} busy={busy} />}
      {step === 3 && <PhysicianScreen state={state} physician={physician} setPhysician={setPhysician} onValidate={validatePhysician} busy={busy} />}
      {step === 4 && <ReportScreen state={state} onReset={() => { setState(null); setForcedStep(null); setPatient(initialPatient); setPhysician({ treatment: "", plan: "", notes: "" }); }} />}
    </main>
  );
}

function PatientScreen({ patient, setPatient, state, onStart, busy }) {
  const update = (field) => (event) => setPatient({ ...patient, [field]: event.target.value });
  return (
    <>
      <section className="layout">
        <div className="panel">
          <h2>INFORMATIONS PATIENT</h2>
          <div className="formGrid">
            <label>Prénom<input placeholder="ex : Karim" value={patient.first_name} onChange={update("first_name")} /></label>
            <label>Âge<input placeholder="ex : 34" value={patient.age} onChange={update("age")} /></label>
            <label>Sexe<select value={patient.sex} onChange={update("sex")}><option value="">-- Sélectionner --</option><option value="male">Masculin</option><option value="female">Féminin</option><option value="other">Autre</option></select></label>
            <label>Antécédents connus<input placeholder="ex : asthme, diabète" value={patient.known_history} onChange={update("known_history")} /></label>
          </div>
          <label>Motif de consultation<textarea placeholder="Décrivez brièvement les symptômes principaux observés par le patient..." value={patient.consultation_reason} onChange={update("consultation_reason")} /></label>
          <p className="hint">Le Diagnostic Agent utilisera ce contexte pour orienter ses 5 questions.</p>
          <label>Durée des symptômes<select value={patient.symptom_duration} onChange={update("symptom_duration")}><option value="">-- Sélectionner --</option><option>Depuis aujourd'hui</option><option>1 à 2 jours</option><option>3 jours</option><option>Plus d'une semaine</option></select></label>
        </div>
        <div className="sideStack">
          <StatusCard state={state} />
          <div className="panel"><h2>SESSION</h2><p className="meta">THREAD ID<br /><b>{state?.thread_id || "-"}</b></p><p className="meta">MODÈLE LLM<br /><b>simulation académique</b></p></div>
        </div>
      </section>
      <Footer action={<button onClick={onStart} disabled={busy}><ArrowRight size={18} /> Démarrer la consultation</button>} endpoint="POST /consultation/start" />
    </>
  );
}

function QuestionsScreen({ state, answer, setAnswer, onSubmit, busy }) {
  const count = state?.question_count || 0;
  return (
    <>
      <section className="layout">
        <div className="panel">
          <div className="panelTitle"><h2>QUESTIONS DU DIAGNOSTIC AGENT</h2><span className="pill">{Math.min(count + 1, 5)} / 5</span></div>
          <div className="questionList">
            {(state.qa_pairs || []).map((item, index) => <QuestionCard key={item.question} item={item} index={index + 1} done />)}
            {state.current_question && <QuestionCard item={{ question: state.current_question, answer }} index={count + 1} active onAnswer={setAnswer} />}
            {Array.from({ length: Math.max(0, 5 - count - 1) }).map((_, index) => <div className="question pending" key={index}>Question {count + index + 2} — en attente</div>)}
          </div>
        </div>
        <div className="sideStack">
          <StatusCard state={state} />
          <div className="panel"><h2>TOOL MCP ACTIF</h2><p className="toolLine">ask_patient</p><p className="toolLine mutedText">recommend_interim_care</p></div>
        </div>
      </section>
      <Footer action={<><button className="secondary"><ArrowLeft size={18} /> Retour</button><button onClick={onSubmit} disabled={busy || !answer.trim()}><ArrowRight size={18} /> Soumettre la réponse</button></>} endpoint={`POST /consultation/resume · thread: ${state.thread_id}`} />
    </>
  );
}

function QuestionCard({ item, index, done, active, onAnswer }) {
  return (
    <div className={`question ${active ? "activeQuestion" : ""}`}>
      <span className="questionLabel"><Stethoscope size={14} /> Question {index}{active ? " — en cours" : ""}</span>
      <strong>{item.question}</strong>
      {done ? <p><span>Réponse patient :</span>{item.answer}</p> : <input placeholder="Tapez la réponse du patient..." value={item.answer} onChange={(event) => onAnswer(event.target.value)} />}
    </div>
  );
}

function PhysicianScreen({ state, physician, setPhysician, onValidate, busy }) {
  const care = state.interim_care || [];
  const update = (field) => (event) => setPhysician({ ...physician, [field]: event.target.value });
  return (
    <>
      <section className="wide">
        <div className="panel">
          <div className="panelTitle"><h2>SYNTHÈSE CLINIQUE PRÉLIMINAIRE</h2><span className="pill">GÉNÉRÉE PAR DIAGNOSTIC AGENT</span></div>
          <div className="summaryBox">{state.diagnostic_summary}</div>
          <h2>RECOMMANDATION INTERMÉDIAIRE</h2>
          <ul className="careList">
            {care.map((item, index) => <li key={item}>{index === 0 ? <HeartPulse /> : index === 1 ? <Droplet /> : index === care.length - 1 ? <TriangleAlert /> : <ClipboardList />}<span>{item}</span></li>)}
          </ul>
        </div>
        <div className="panel physicianPanel">
          <div className="reviewHead"><div><strong>Intervention médecin traitant</strong><p>Human-in-the-Loop — votre validation est requise</p></div><span className="badge warning">En attente</span></div>
          <div className="twoCols">
            <label>Traitement proposé<textarea placeholder="Ex : Paracétamol 1g x3/j..." value={physician.treatment} onChange={update("treatment")} /></label>
            <label>Conduite à tenir<textarea placeholder="Ex : Contrôle dans 48h..." value={physician.plan} onChange={update("plan")} /></label>
          </div>
          <label>Commentaire additionnel (optionnel)<textarea placeholder="Remarques du médecin traitant..." value={physician.notes} onChange={update("notes")} /></label>
          <button onClick={onValidate} disabled={busy}><ArrowRight size={18} /> Valider et générer le rapport</button>
        </div>
      </section>
    </>
  );
}

function ReportScreen({ state, onReset }) {
  const patientName = `${state.patient?.first_name || "Patient"}, ${state.patient?.age || "-"} ans`;
  const tags = useMemo(() => (state.interim_care || []).slice(0, 4), [state]);
  return (
    <>
      <section className="layout reportLayout">
        <article className="panel report">
          <div className="reportHeader"><div><h2>Rapport d'orientation clinique</h2><p>Généré par Report Agent · 18 mai 2026</p></div><button className="iconBtn"><Download size={16} /> PDF</button><button className="iconBtn"><Copy size={16} /> Copier</button></div>
          <div className="reportMeta"><span>PATIENT<b>{patientName}</b></span><span>THREAD ID<b>{state.thread_id}</b></span><span>DURÉE<b>{state.patient?.symptom_duration || "-"}</b></span><span>STATUT<b className="ok">Complété</b></span></div>
          <ReportSection icon={<FileText />} title="SYNTHÈSE CLINIQUE">{state.diagnostic_summary}</ReportSection>
          <ReportSection icon={<HeartPulse />} title="RECOMMANDATION INTERMÉDIAIRE"><div className="tags">{tags.map((tag) => <span key={tag}>{tag.replace(".", "")}</span>)}</div></ReportSection>
          <ReportSection icon={<Stethoscope />} title="TRAITEMENT PRESCRIT PAR LE MÉDECIN">{state.physician_treatment?.treatment}</ReportSection>
          <ReportSection icon={<ClipboardList />} title="CONDUITE À TENIR">{state.physician_treatment?.plan}</ReportSection>
          <div className="notice"><TriangleAlert size={18} /> Ce système ne remplace pas une consultation médicale. Ce rapport est produit dans le cadre d'un exercice académique et ne constitue pas un diagnostic médical.</div>
        </article>
        <div className="sideStack"><StatusCard state={state} title="WORKFLOW COMPLÉTÉ" /><button className="fullBtn" onClick={onReset}><Plus size={18} /> Nouvelle consultation</button></div>
      </section>
      <Footer action={<button className="secondary"><ArrowLeft size={18} /> Retour</button>} endpoint={`GET /consultation/${state.thread_id}/report`} />
    </>
  );
}

function ReportSection({ icon, title, children }) {
  return <section className="reportSection"><h3>{icon}{title}</h3><div>{children}</div></section>;
}

function Footer({ action, endpoint }) {
  return <footer className="footer"><div className="actions">{action}</div><span>{endpoint}</span></footer>;
}
