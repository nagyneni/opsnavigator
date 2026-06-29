import { useEffect, useMemo, useState } from "react";
import {
  Activity,
  AlertTriangle,
  BarChart3,
  BookOpen,
  Database,
  Moon,
  Search,
  ServerCrash,
  ShieldAlert,
  Sparkles,
  Sun,
} from "lucide-react";
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { fetchStats, troubleshoot } from "./api";

const DEMO_REQUEST = {
  error_message: "504 timeout while calling payments-api",
  api_name: "payments-api",
  correlation_id: "corr-demo-timeout",
  environment: "Prod",
};

const emptyResult = {
  root_cause: "",
  evidence: [],
  resolution_steps: [],
  matched_runbook: "",
  similar_incidents: [],
  confidence: "",
  matched_logs: [],
};

function StatCard({ icon: Icon, label, value, accent }) {
  return (
    <section className="stat-card">
      <div className={`stat-icon ${accent}`}>
        <Icon size={20} />
      </div>
      <div>
        <p>{label}</p>
        <strong>{value}</strong>
      </div>
    </section>
  );
}

function App() {
  const [form, setForm] = useState(DEMO_REQUEST);
  const [stats, setStats] = useState(null);
  const [result, setResult] = useState(emptyResult);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [dark, setDark] = useState(true);

  useEffect(() => {
    document.documentElement.dataset.theme = dark ? "dark" : "light";
  }, [dark]);

  useEffect(() => {
    fetchStats().then(setStats).catch((err) => setError(err.message));
  }, []);

  const statusBars = useMemo(() => {
    if (!stats?.by_status) return [];
    return Object.entries(stats.by_status).map(([name, value]) => ({ name, value }));
  }, [stats]);

  async function onSubmit(event) {
    event.preventDefault();
    setLoading(true);
    setError("");
    try {
      const data = await troubleshoot(form);
      setResult(data);
    } catch (err) {
      setError(err.message || "Unable to troubleshoot the issue.");
    } finally {
      setLoading(false);
    }
  }

  function updateField(event) {
    const { name, value } = event.target;
    setForm((current) => ({ ...current, [name]: value }));
  }

  return (
    <main className="app-shell">
      <header className="topbar">
        <div className="brand">
          <div className="brand-mark">
            <Sparkles size={22} />
          </div>
          <div>
            <h1>OpsNavigator</h1>
            <p>AI troubleshooting workspace for API support teams</p>
          </div>
        </div>
        <button className="icon-button" onClick={() => setDark((value) => !value)} aria-label="Toggle theme">
          {dark ? <Sun size={19} /> : <Moon size={19} />}
        </button>
      </header>

      {error && (
        <div className="error-banner">
          <AlertTriangle size={18} />
          <span>{error}</span>
        </div>
      )}

      <section className="stats-grid">
        <StatCard icon={Activity} label="Indexed Logs" value={stats?.total_logs ?? "..."} accent="blue" />
        <StatCard icon={ShieldAlert} label="Top Status" value={statusBars[statusBars.length - 1]?.name ?? "..."} accent="rose" />
        <StatCard icon={BookOpen} label="Runbooks" value="9" accent="green" />
        <StatCard icon={Database} label="Incidents" value="25" accent="gold" />
      </section>

      <section className="workspace-grid">
        <form className="query-panel" onSubmit={onSubmit}>
          <div className="panel-heading">
            <div>
              <h2>Troubleshoot</h2>
              <p>Search Splunk-style logs, runbooks, and incident history.</p>
            </div>
            <Search size={22} />
          </div>

          <label>
            Error Message
            <textarea name="error_message" value={form.error_message} onChange={updateField} rows="4" />
          </label>

          <div className="field-row">
            <label>
              API Name
              <input name="api_name" value={form.api_name} onChange={updateField} />
            </label>
            <label>
              Correlation ID
              <input name="correlation_id" value={form.correlation_id} onChange={updateField} />
            </label>
          </div>

          <label>
            Environment
            <select name="environment" value={form.environment} onChange={updateField}>
              <option>Dev</option>
              <option>QA</option>
              <option>UAT</option>
              <option>Prod</option>
            </select>
          </label>

          <button className="primary-button" disabled={loading}>
            {loading ? <span className="spinner" /> : <Search size={18} />}
            {loading ? "Searching evidence" : "Search"}
          </button>
        </form>

        <section className="result-panel">
          <div className="panel-heading">
            <div>
              <h2>Diagnosis</h2>
              <p>Grounded response from retrieved evidence.</p>
            </div>
            <span className={`confidence ${result.confidence?.toLowerCase() || "empty"}`}>
              {result.confidence || "Ready"}
            </span>
          </div>

          {result.root_cause ? (
            <div className="result-grid">
              <article className="result-block wide">
                <h3>Likely Root Cause</h3>
                <p>{result.root_cause}</p>
              </article>

              <article className="result-block">
                <h3>Supporting Evidence</h3>
                <ul>{result.evidence.map((item) => <li key={item}>{item}</li>)}</ul>
              </article>

              <article className="result-block">
                <h3>Recommended Resolution Steps</h3>
                <ol>{result.resolution_steps.map((item) => <li key={item}>{item}</li>)}</ol>
              </article>

              <article className="result-block">
                <h3>Matching Runbook</h3>
                <p className="pill-line">{result.matched_runbook}</p>
              </article>

              <article className="result-block">
                <h3>Similar Historical Incidents</h3>
                <div className="incident-list">
                  {result.similar_incidents.map((id) => <span key={id}>{id}</span>)}
                </div>
              </article>
            </div>
          ) : (
            <div className="empty-state">
              <ServerCrash size={34} />
              <p>Run a search to generate an evidence-backed diagnosis.</p>
            </div>
          )}
        </section>
      </section>

      <section className="lower-grid">
        <section className="chart-panel">
          <div className="panel-heading">
            <div>
              <h2>Log Statistics</h2>
              <p>HTTP status distribution across demo Splunk logs.</p>
            </div>
            <BarChart3 size={22} />
          </div>
          <ResponsiveContainer width="100%" height={230}>
            <BarChart data={statusBars} margin={{ top: 10, right: 8, left: -20, bottom: 0 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="var(--grid)" />
              <XAxis dataKey="name" stroke="var(--muted)" />
              <YAxis stroke="var(--muted)" />
              <Tooltip contentStyle={{ background: "var(--panel)", border: "1px solid var(--border)" }} />
              <Bar dataKey="value" fill="var(--accent)" radius={[6, 6, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </section>

        <section className="logs-panel">
          <div className="panel-heading">
            <div>
              <h2>Matched Log Entries</h2>
              <p>Top correlated gateway and application events.</p>
            </div>
          </div>
          <div className="log-table">
            {(result.matched_logs || []).map((log) => (
              <div className="log-row" key={`${log.correlation_id}-${log.timestamp}`}>
                <span className="status-code">{log.http_status}</span>
                <div>
                  <strong>{log.api_name}</strong>
                  <p>{log.message}</p>
                  <small>{log.environment} | {log.correlation_id} | {log.owning_team}</small>
                </div>
              </div>
            ))}
            {!result.matched_logs?.length && <p className="muted">Matched logs appear after a search.</p>}
          </div>
        </section>
      </section>
    </main>
  );
}

export default App;
