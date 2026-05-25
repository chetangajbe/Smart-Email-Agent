export default function EmailList({ emails, selectedId, onSelect, loading }) {
  if (!emails.length) {
    return (
      <div className="email-list">
        <div className="empty-state">
          <span className="icon">📭</span>
          <p>No emails loaded.<br />Is the backend running?</p>
        </div>
      </div>
    );
  }

  return (
    <div className="email-list">
      {emails.map((email) => (
        <div
          key={email.id}
          className={`email-item ${selectedId === email.id ? "active" : ""} ${loading && selectedId === email.id ? "processing" : ""}`}
          onClick={() => !loading && onSelect(email)}
        >
          <div className="email-sender">{email.sender}</div>
          <div className="email-subject">{email.subject}</div>
          <div className="email-preview">{email.body}</div>
          <div className="email-meta">
            <span className="email-time">
              {new Date(email.timestamp).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" })}
            </span>
            {selectedId === email.id && loading ? (
              <span className="run-badge">⏳ Running...</span>
            ) : (
              <span className="run-badge">▶ Run Agent</span>
            )}
          </div>
        </div>
      ))}
    </div>
  );
}
