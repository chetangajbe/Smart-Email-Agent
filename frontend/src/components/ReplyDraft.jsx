import { useState } from "react";

export default function ReplyDraft({ result, loading }) {
  const [copied, setCopied] = useState(false);

  const handleCopy = () => {
    if (result?.draft_reply) {
      navigator.clipboard.writeText(result.draft_reply);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    }
  };

  if (loading) {
    return (
      <div className="reply-panel">
        <div className="empty-state">
          <div className="spinner" />
          <p>Drafting reply...</p>
        </div>
      </div>
    );
  }

  if (!result) {
    return (
      <div className="reply-panel">
        <div className="empty-state">
          <span className="icon">✉️</span>
          <p>Your AI-drafted reply<br />will appear here</p>
        </div>
      </div>
    );
  }

  return (
    <div className="reply-panel">
      <div className="reply-box">{result.draft_reply}</div>
      <button className="copy-btn" onClick={handleCopy}>
        {copied ? "✓ Copied!" : "📋 Copy Reply"}
      </button>
    </div>
  );
}
