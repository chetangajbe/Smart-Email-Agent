from pydantic import BaseModel
from typing import Optional, List


class Email(BaseModel):
    id: str
    sender: str
    subject: str
    body: str
    timestamp: str


class AgentRequest(BaseModel):
    email: Email


class ToolCall(BaseModel):
    tool_name: str
    input: dict
    output: str


class AgentResponse(BaseModel):
    email_id: str
    reasoning: str
    tool_calls: List[ToolCall]
    draft_reply: str
    confidence: float


class MemoryStoreRequest(BaseModel):
    email_id: str
    content: str
    metadata: Optional[dict] = {}


class MemorySearchResponse(BaseModel):
    results: List[dict]
