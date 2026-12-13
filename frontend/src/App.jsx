import React from "react";
import { useState } from "react";
import { Bot, Play, Terminal, FileCode2, Clock3, CheckCircle2, AlertCircle } from "lucide-react";

const API = "http://localhost:8000";

export default function App() {
  const [prompt, setPrompt] = useState("");
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");

  async function runAgent(e) {
    e.preventDefault();
    if (prompt.trim().length < 5) return;
    setLoading(true);
    setError("");
    setResult(null);
    try {
      const response = await fetch(`${API}/api/run`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ prompt })
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || "Agent request failed");
      setResult(data);
    } catch (err) {
      setError(err.message || "Could not connect to the backend.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="app-shell">
      <header className="topbar">
        <div className="brand"><div className="brand-icon"><Bot size={23}/></div><div><b>CodePilot</b><span>Autonomous coding workspace</span></div></div>
        <div className="status"><span className="dot"/> Docker sandbox enabled</div>
      </header>

      <section className="hero">
        <div className="eyebrow">AI SOFTWARE ENGINEER</div>
        <h1>What should we <em>build</em> today?</h1>
        <p>Describe a task. Your AI agent will plan, write, execute, test and fix code in an isolated sandbox.</p>
      </section>

      <form className="prompt-card" onSubmit={runAgent}>
        <label htmlFor="task">YOUR TASK</label>
        <textarea id="task" value={prompt} onChange={e => setPrompt(e.target.value)}
          placeholder="Build a Python calculator with addition, subtraction, multiplication and division. Include tests and run them."
          rows={5} disabled={loading}/>
        <div className="prompt-footer">
          <span>Be specific about language, features and tests.</span>
          <button disabled={loading || prompt.trim().length < 5}>
            {loading ? <><span className="spinner"/> Working...</> : <><Play size={16} fill="currentColor"/> Run agent</>}
          </button>
        </div>
      </form>

      {loading && <div className="working"><span className="spinner dark"/> Agent is working through your task. This can take a minute...</div>}
      {error && <div className="error"><AlertCircle size={18}/>{error}</div>}

      {result && <section className="results">
        <div className="section-heading"><div><CheckCircle2 size={19}/><h2>Agent result</h2></div><small>Task {result.task_id.slice(0, 8)}</small></div>
        <article className="panel">
          <h3>Final response</h3>
          <pre className="answer">{result.answer}</pre>
        </article>
        <article className="panel">
          <h3><FileCode2 size={17}/> Workspace files</h3>
          <pre>{result.files || "No files created."}</pre>
        </article>
        <article className="panel">
          <h3><Terminal size={17}/> Agent activity ({result.logs.length} tool calls)</h3>
          {result.logs.map((log, i) => <details className="log" key={i}>
            <summary><span className="step">Step {log.step}</span><b>{log.tool}</b><Clock3 size={14}/></summary>
            <pre>{JSON.stringify(log.input, null, 2)}</pre>
            <pre>{typeof log.output === "string" ? log.output : JSON.stringify(log.output, null, 2)}</pre>
          </details>)}
        </article>
      </section>}

      <footer>CodePilot · AI-generated code runs in a restricted Docker container</footer>
    </main>
  );
}
