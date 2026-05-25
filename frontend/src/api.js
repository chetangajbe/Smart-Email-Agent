const BASE_URL = "http://localhost:8000";

export async function fetchEmails() {
  const res = await fetch(`${BASE_URL}/emails`);
  if (!res.ok) throw new Error("Failed to fetch emails");
  return res.json();
}

export async function processEmail(email) {
  const res = await fetch(`${BASE_URL}/agent/process`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email }),
  });
  if (!res.ok) throw new Error("Agent processing failed");
  return res.json();
}

export async function searchMemory(query, topK = 3) {
  const res = await fetch(`${BASE_URL}/memory/search?query=${encodeURIComponent(query)}&top_k=${topK}`);
  if (!res.ok) throw new Error("Memory search failed");
  return res.json();
}

export async function healthCheck() {
  const res = await fetch(`${BASE_URL}/health`);
  return res.json();
}
