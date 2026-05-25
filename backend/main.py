"""
Smart Email Assistant Agent — FastAPI Backend
Main entry point with all REST API endpoints.
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from typing import List
import uuid
from datetime import datetime

from models import Email, AgentRequest, AgentResponse, MemoryStoreRequest, MemorySearchResponse
from agent import EmailAgent
from rag import get_rag

app = FastAPI(
    title="Smart Email Assistant Agent",
    description="Agentic AI that reads emails and drafts intelligent replies using Claude + RAG",
    version="1.0.0"
)

# CORS for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize agent (lazy loaded)
_agent = None

def get_agent() -> EmailAgent:
    global _agent
    if _agent is None:
        _agent = EmailAgent()
    return _agent


# Sample emails for demo purposes
SAMPLE_EMAILS = [
    Email(
        id="email_001",
        sender="manager@company.com",
        subject="Q3 Project Status Update Required",
        body=(
            "Hi,\n\nCould you please send me the current status of the Q3 backend migration project? "
            "The leadership team needs an update by EOD Friday. Please include: "
            "1) What's completed, 2) What's pending, 3) Any blockers.\n\nThanks,\nSarah"
        ),
        timestamp="2024-05-23T09:00:00Z"
    ),
    Email(
        id="email_002",
        sender="client@startup.io",
        subject="API Integration Issue - URGENT",
        body=(
            "Hello,\n\nWe are facing a critical issue with your REST API. "
            "Our payment service is returning 500 errors since yesterday afternoon. "
            "This is blocking our production release scheduled for tomorrow morning. "
            "Please treat this as urgent and respond ASAP.\n\nBest,\nRaj Patel"
        ),
        timestamp="2024-05-23T10:30:00Z"
    ),
    Email(
        id="email_003",
        sender="hr@company.com",
        subject="Performance Review Scheduling",
        body=(
            "Dear Team Member,\n\nYour annual performance review is scheduled for next week. "
            "Please fill out the self-assessment form linked below and share it with your manager "
            "at least 2 days before your review. Let me know if you have any scheduling conflicts.\n\n"
            "Best regards,\nHR Team"
        ),
        timestamp="2024-05-23T11:00:00Z"
    ),
    Email(
        id="email_004",
        sender="recruiter@techcorp.com",
        subject="Exciting Senior Engineer Opportunity",
        body=(
            "Hi Chetan,\n\nI came across your profile and was impressed by your experience "
            "with React, Node.js, and AWS. We have a Senior Full-Stack Engineer role at TechCorp "
            "that pays 20-25 LPA + ESOPs. Would you be open to a quick 15-minute call this week?\n\n"
            "Thanks,\nPriya - Technical Recruiter"
        ),
        timestamp="2024-05-23T14:00:00Z"
    ),
]


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    rag = get_rag()
    return {
        "status": "healthy",
        "memory_count": rag.get_count(),
        "timestamp": datetime.utcnow().isoformat()
    }


@app.get("/emails", response_model=List[Email])
async def list_emails():
    """Return sample emails for demo."""
    return SAMPLE_EMAILS


@app.post("/agent/process", response_model=AgentResponse)
async def process_email(request: AgentRequest):
    """
    Main endpoint — runs the AI agent on an email.
    
    The agent will:
    1. Read the email
    2. Search memory for context
    3. Analyze sentiment
    4. Draft a reply
    """
    try:
        agent = get_agent()
        result = await agent.process(request.email)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Agent error: {str(e)}")


@app.post("/memory/store")
async def store_memory(request: MemoryStoreRequest):
    """Store an email in vector memory."""
    rag = get_rag()
    success = rag.store(
        email_id=request.email_id,
        content=request.content,
        metadata=request.metadata
    )
    if not success:
        raise HTTPException(status_code=500, detail="Failed to store in memory")
    return {"message": "Stored successfully", "email_id": request.email_id}


@app.get("/memory/search", response_model=MemorySearchResponse)
async def search_memory(query: str, top_k: int = 3):
    """Search vector memory for similar past emails."""
    rag = get_rag()
    results = rag.search(query, top_k)
    return MemorySearchResponse(results=results)


@app.get("/memory/count")
async def memory_count():
    """Return total emails stored in memory."""
    rag = get_rag()
    return {"count": rag.get_count()}


@app.delete("/memory/{email_id}")
async def delete_from_memory(email_id: str):
    """Delete a specific email from memory."""
    rag = get_rag()
    success = rag.delete(email_id)
    if not success:
        raise HTTPException(status_code=404, detail="Email not found in memory")
    return {"message": f"Deleted {email_id} from memory"}
