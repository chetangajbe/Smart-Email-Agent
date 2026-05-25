# 🤖 Smart Email Assistant Agent

An **Agentic AI** application that reads your emails, understands context, and drafts intelligent replies — powered by Claude AI with tool calling, RAG pipelines, and multi-step reasoning.

![Python](https://img.shields.io/badge/Python-3.10+-blue) ![FastAPI](https://img.shields.io/badge/FastAPI-0.110-green) ![React](https://img.shields.io/badge/React-18-blue) ![Claude](https://img.shields.io/badge/Claude-API-orange) ![Docker](https://img.shields.io/badge/Docker-Ready-blue)

---

## 🚀 Features

- **Agentic AI Loop** — Claude autonomously reads email context, searches memory, and drafts replies
- **RAG Pipeline** — Stores past email summaries in ChromaDB vector store for contextual memory
- **Tool Calling** — Agent uses tools: `read_email`, `search_memory`, `draft_reply`, `send_reply`
- **Multi-step Reasoning** — Chain-of-thought prompting for intelligent decision making
- **REST API** — FastAPI backend with async endpoints
- **React Dashboard** — Clean UI to view emails, agent reasoning, and drafted replies
- **Docker Ready** — One command to run everything

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────┐
│                   React Frontend                     │
│          (Email List + Agent Reasoning UI)           │
└──────────────────────┬──────────────────────────────┘
                       │ REST API
┌──────────────────────▼──────────────────────────────┐
│                  FastAPI Backend                      │
│                                                       │
│  ┌─────────────────────────────────────────────┐    │
│  │            Agentic AI Loop                   │    │
│  │                                               │    │
│  │   Email Input → Claude Agent → Tool Calls    │    │
│  │        ↓              ↓            ↓         │    │
│  │   Read Email    Search Memory   Draft Reply  │    │
│  └──────────────────────┬────────────────────── ┘   │
│                          │                            │
│  ┌───────────────────────▼──────────────────────┐   │
│  │         RAG Memory Layer (ChromaDB)           │   │
│  │    Vector embeddings of past email context    │   │
│  └──────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────┘
```

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| **AI Agent** | Anthropic Claude API (Tool Calling) |
| **RAG / Vector DB** | ChromaDB + Sentence Transformers |
| **Backend** | Python, FastAPI, Async |
| **Frontend** | React 18, Axios |
| **Containerization** | Docker, Docker Compose |
| **Testing** | Pytest, unittest |

---

## 📦 Installation

### Prerequisites
- Python 3.10+
- Node.js 18+
- Docker & Docker Compose (optional)
- Anthropic API Key → [Get one here](https://console.anthropic.com)

### 1. Clone the repo
```bash
git clone https://github.com/YOUR_USERNAME/smart-email-agent.git
cd smart-email-agent
```

### 2. Setup environment
```bash
cp .env.example .env
# Edit .env and add your ANTHROPIC_API_KEY
```

### 3. Run with Docker (Recommended)
```bash
docker-compose up --build
```

### 4. Run manually

**Backend:**
```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

**Frontend:**
```bash
cd frontend
npm install
npm start
```

---

## 🔑 Environment Variables

```env
ANTHROPIC_API_KEY=your_key_here
CHROMA_PERSIST_DIR=./chroma_db
MAX_TOKENS=1024
MODEL=claude-sonnet-4-20250514
```

---

## 📡 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/emails` | List sample emails |
| `POST` | `/agent/process` | Run agent on an email |
| `GET` | `/memory/search?query=` | Search vector memory |
| `POST` | `/memory/store` | Store email in memory |
| `GET` | `/health` | Health check |

---

## 🧠 How the Agent Works

1. **Email received** → Agent reads subject, sender, body
2. **Memory search** → RAG retrieves similar past emails from ChromaDB
3. **Claude reasoning** → LLM decides what tools to call (chain-of-thought)
4. **Tool execution** → `draft_reply` tool called with context
5. **Reply generated** → Streamed back to frontend with reasoning trace

---

## 🧪 Running Tests

```bash
cd backend
pytest tests/ -v
```

---

## 📁 Project Structure

```
smart-email-agent/
├── backend/
│   ├── main.py              # FastAPI app entry point
│   ├── agent.py             # Agentic AI loop (Claude + tools)
│   ├── rag.py               # RAG pipeline (ChromaDB)
│   ├── tools.py             # Tool definitions for Claude
│   ├── models.py            # Pydantic data models
│   ├── requirements.txt     # Python dependencies
│   └── tests/
│       ├── test_agent.py
│       └── test_rag.py
├── frontend/
│   ├── src/
│   │   ├── App.jsx          # Main React component
│   │   ├── components/
│   │   │   ├── EmailList.jsx
│   │   │   ├── AgentPanel.jsx
│   │   │   └── ReplyDraft.jsx
│   │   └── api.js           # API calls
│   └── package.json
├── .env.example
├── docker-compose.yml
├── Dockerfile.backend
├── Dockerfile.frontend
└── README.md
```

---

## 🤝 Contributing

PRs welcome! Please open an issue first to discuss changes.

---

## 📜 License

MIT License — free to use and modify.

---

## 👨‍💻 Author

**Chetan Gajbe** — Full-Stack Software Engineer  
[GitHub](https://github.com/chetangajbe) | [Email](mailto:gajbechetan3@gmail.com)
