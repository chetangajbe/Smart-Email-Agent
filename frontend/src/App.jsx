import { useState, useEffect } from "react";
import EmailList from "./components/EmailList";
import AgentPanel from "./components/AgentPanel";
import ReplyDraft from "./components/ReplyDraft";
import { fetchEmails, processEmail } from "./api";
import "./App.css";

export default function App() {
  const [emails, setEmails] = useState([]);
  const [selectedEmail, setSelectedEmail] = useState(null);
  const [agentResult, setAgentResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetchEmails()
      .then(setEmails)
      .catch(() => setError("Could not connect to backend. Is it running on port 8000?"));
  }, []);

  const handleProcessEmail = async (email) => {
    setSelectedEmail(email);
    setAgentResult(null);
    setLoading(true);
    setError(null);
    try {
      const result = await processEmail(email);
      setAgentResult(result);
    } catch (e) {
      setError("Agent error: " + e.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="app">
      <header className="app-header">
        <div className="header-left">
          <span className="logo">⚡</span>
          <div>
            <h1>Smart Email Agent</h1>
            <p>Powered by Claude AI · Tool Calling · RAG Memory</p>
          </div>
        </div>
        <div className="header-badge">Agentic AI</div>
      </header>

      {error && (
        <div className="error-banner">⚠️ {error}</div>
      )}

      <main className="app-main">
        <section className="panel panel-emails">
          <h2>📬 Inbox</h2>
          <EmailList
            emails={emails}
            selectedId={selectedEmail?.id}
            onSelect={handleProcessEmail}
            loading={loading}
          />
        </section>

        <section className="panel panel-agent">
          <h2>🧠 Agent Reasoning</h2>
          <AgentPanel result={agentResult} loading={loading} />
        </section>

        <section className="panel panel-reply">
          <h2>✉️ Draft Reply</h2>
          <ReplyDraft result={agentResult} loading={loading} />
        </section>
      </main>
    </div>
  );
}
