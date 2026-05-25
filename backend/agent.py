"""
Agentic AI Loop — Core of the Smart Email Assistant.

This module implements the agent that:
1. Receives an email
2. Autonomously calls tools (read, search memory, analyze, draft)
3. Returns a complete response with reasoning trace
"""

import os
import re
import anthropic
from typing import Dict, List, Tuple
from dotenv import load_dotenv

from tools import AGENT_TOOLS, SYSTEM_PROMPT
from rag import get_rag
from models import Email, AgentResponse, ToolCall

load_dotenv()

ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
MODEL = os.getenv("MODEL", "claude-sonnet-4-20250514")
MAX_TOKENS = int(os.getenv("MAX_TOKENS", "1024"))


class EmailAgent:
    """
    Agentic AI that processes emails using Claude's tool calling.
    Implements a ReAct-style loop: Reason → Act → Observe → Repeat.
    """

    def __init__(self):
        self.client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
        self.rag = get_rag()
        print(f"[Agent] Initialized with model: {MODEL}")

    def _execute_tool(self, tool_name: str, tool_input: Dict, email: Email) -> str:
        """
        Execute a tool call and return the result as a string.
        This is where tools actually run — the agent's "hands".
        """
        if tool_name == "read_email":
            return (
                f"Email ID: {email.id}\n"
                f"From: {email.sender}\n"
                f"Subject: {email.subject}\n"
                f"Timestamp: {email.timestamp}\n"
                f"Body:\n{email.body}"
            )

        elif tool_name == "search_memory":
            query = tool_input.get("query", email.subject)
            top_k = tool_input.get("top_k", 3)
            results = self.rag.search(query, top_k)

            if not results:
                return "No relevant past emails found in memory."

            output = f"Found {len(results)} relevant past emails:\n\n"
            for i, r in enumerate(results, 1):
                output += f"{i}. [Similarity: {r['similarity']}]\n"
                output += f"   Content: {r['content'][:200]}...\n"
                if r.get("metadata"):
                    output += f"   Metadata: {r['metadata']}\n"
                output += "\n"
            return output

        elif tool_name == "analyze_sentiment":
            body = tool_input.get("email_body", email.body).lower()
            urgency_words = ["urgent", "asap", "immediately", "deadline", "critical", "emergency"]
            positive_words = ["thanks", "great", "pleased", "happy", "appreciate", "wonderful"]
            negative_words = ["disappointed", "frustrated", "issue", "problem", "complaint", "unhappy"]

            urgency = "HIGH" if any(w in body for w in urgency_words) else "NORMAL"
            sentiment = "POSITIVE" if any(w in body for w in positive_words) else \
                        "NEGATIVE" if any(w in body for w in negative_words) else "NEUTRAL"

            return f"Sentiment: {sentiment}\nUrgency: {urgency}\nRecommended tone: {'formal and prompt' if urgency == 'HIGH' else 'professional and friendly'}"

        elif tool_name == "draft_reply":
            tone = tool_input.get("tone", "professional")
            key_points = tool_input.get("key_points", [])
            include_context = tool_input.get("include_context", False)

            points_text = "\n".join(f"- {p}" for p in key_points) if key_points else "- Address the main request"
            context_note = "\n[Note: Reply incorporates relevant context from past emails]" if include_context else ""

            return (
                f"Draft parameters set:\n"
                f"Tone: {tone}\n"
                f"Key points to address:\n{points_text}"
                f"{context_note}\n"
                f"[Ready to generate full reply in final response]"
            )

        else:
            return f"Unknown tool: {tool_name}"

    def _store_in_memory(self, email: Email):
        """Store the processed email in RAG memory for future context."""
        content = f"Subject: {email.subject}\nFrom: {email.sender}\nBody: {email.body}"
        self.rag.store(
            email_id=email.id,
            content=content,
            metadata={
                "sender": email.sender,
                "subject": email.subject,
                "timestamp": email.timestamp
            }
        )

    def _parse_final_response(self, text: str) -> Tuple[str, str, float]:
        """Parse the agent's final text response."""
        reasoning = ""
        draft_reply = ""
        confidence = 0.85

        reasoning_match = re.search(r"REASONING:\s*(.*?)(?=DRAFT_REPLY:|$)", text, re.DOTALL)
        reply_match = re.search(r"DRAFT_REPLY:\s*(.*?)(?=CONFIDENCE:|$)", text, re.DOTALL)
        confidence_match = re.search(r"CONFIDENCE:\s*([\d.]+)", text)

        if reasoning_match:
            reasoning = reasoning_match.group(1).strip()
        if reply_match:
            draft_reply = reply_match.group(1).strip()
        if confidence_match:
            confidence = float(confidence_match.group(1))

        # Fallback: use full text if parsing fails
        if not draft_reply:
            draft_reply = text.strip()
        if not reasoning:
            reasoning = "Agent processed email and generated reply."

        return reasoning, draft_reply, confidence

    async def process(self, email: Email) -> AgentResponse:
        """
        Main agentic loop — process an email end-to-end.

        Uses Claude's tool calling in an autonomous loop until
        the agent decides it has enough info to respond.

        Args:
            email: The Email object to process

        Returns:
            AgentResponse with reasoning, tool calls, and draft reply
        """
        print(f"\n[Agent] Processing email: {email.id} | Subject: {email.subject}")

        messages = [
            {
                "role": "user",
                "content": (
                    f"Process this email and draft a reply:\n\n"
                    f"Email ID: {email.id}\n"
                    f"From: {email.sender}\n"
                    f"Subject: {email.subject}\n"
                    f"Body: {email.body}\n\n"
                    f"Use your tools step by step: read_email → search_memory → analyze_sentiment → draft_reply"
                )
            }
        ]

        tool_calls_log: List[ToolCall] = []
        final_reasoning = ""
        final_draft = ""
        final_confidence = 0.85

        # Agentic loop — runs until Claude stops calling tools
        max_iterations = 10
        iteration = 0

        while iteration < max_iterations:
            iteration += 1
            print(f"[Agent] Iteration {iteration}")

            response = self.client.messages.create(
                model=MODEL,
                max_tokens=MAX_TOKENS,
                system=SYSTEM_PROMPT,
                tools=AGENT_TOOLS,
                messages=messages
            )

            print(f"[Agent] Stop reason: {response.stop_reason}")

            # Check if agent is done
            if response.stop_reason == "end_turn":
                # Extract final text response
                for block in response.content:
                    if hasattr(block, "text"):
                        final_reasoning, final_draft, final_confidence = self._parse_final_response(block.text)
                break

            # Process tool calls
            if response.stop_reason == "tool_use":
                # Add assistant message to history
                messages.append({"role": "assistant", "content": response.content})

                tool_results = []
                for block in response.content:
                    if block.type == "tool_use":
                        print(f"[Agent] Tool called: {block.name} | Input: {block.input}")

                        # Execute the tool
                        result = self._execute_tool(block.name, block.input, email)

                        # Log the tool call
                        tool_calls_log.append(ToolCall(
                            tool_name=block.name,
                            input=block.input,
                            output=result[:300]  # truncate for response
                        ))

                        tool_results.append({
                            "type": "tool_result",
                            "tool_use_id": block.id,
                            "content": result
                        })

                # Add tool results to conversation
                messages.append({"role": "user", "content": tool_results})

            else:
                # Unexpected stop reason
                print(f"[Agent] Unexpected stop reason: {response.stop_reason}")
                break

        # Store email in RAG memory for future context
        self._store_in_memory(email)

        print(f"[Agent] Done. Tools used: {len(tool_calls_log)}")

        return AgentResponse(
            email_id=email.id,
            reasoning=final_reasoning,
            tool_calls=tool_calls_log,
            draft_reply=final_draft,
            confidence=final_confidence
        )
