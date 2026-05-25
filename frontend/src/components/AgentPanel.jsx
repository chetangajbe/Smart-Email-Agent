export default function AgentPanel({ result, loading }) {
  if (loading) {
    return (
      <div className="agent-panel">
        <div className="empty-state">
          <div className="spinner" />
          <p>Agent is reasoning...<br />Tool calls in progress</p>
        </div>
      </div>
    );
  }

  if (!result) {
    return (
      <div className="agent-panel">
        <div className="empty-state">
          <span className="icon">🤖</span>
          <p>Select an email to run<br />the AI agent on it</p>
        </div>
      </div>
    );
  }

  const confidencePct = Math.round(result.confidence * 100);

  return (
    <div className="agent-panel">
      {/* Tool calls */}
      <div className="agent-section">
        <div className="agent-section-title">🔧 Tool Calls ({result.tool_calls?.length || 0})</div>
        {result.tool_calls?.map((tc, i) => (
          <div className="tool-call" key={i}>
            <div className="tool-call-header">
              <span className="tool-name">{tc.tool_name}</span>
              <span className="tool-status">✓ Done</span>
            </div>
            <div className="tool-output">{tc.output}</div>
          </div>
        ))}
      </div>

      {/* Reasoning */}
      <div className="agent-section">
        <div className="agent-section-title">💭 Reasoning</div>
        <div className="reasoning-box">{result.reasoning || "No reasoning captured."}</div>
      </div>

      {/* Confidence */}
      <div className="agent-section">
        <div className="confidence-label">Confidence: {confidencePct}%</div>
        <div className="confidence-bar">
          <div className="confidence-fill" style={{ width: `${confidencePct}%` }} />
        </div>
      </div>
    </div>
  );
}
