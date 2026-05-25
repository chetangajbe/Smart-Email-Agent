"""
Tool definitions for the Claude AI agent.
These tools are passed to the Anthropic API for tool calling / function calling.
"""

AGENT_TOOLS = [
    {
        "name": "read_email",
        "description": "Read and parse the full email content including sender, subject, and body. Use this first to understand the email.",
        "input_schema": {
            "type": "object",
            "properties": {
                "email_id": {
                    "type": "string",
                    "description": "The unique ID of the email to read"
                }
            },
            "required": ["email_id"]
        }
    },
    {
        "name": "search_memory",
        "description": "Search the vector memory store for past emails or context similar to the current email. Use this to find relevant history.",
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "A natural language query to search past email memory"
                },
                "top_k": {
                    "type": "integer",
                    "description": "Number of results to return (default: 3)",
                    "default": 3
                }
            },
            "required": ["query"]
        }
    },
    {
        "name": "draft_reply",
        "description": "Draft a professional, context-aware email reply based on the email content and any memory retrieved.",
        "input_schema": {
            "type": "object",
            "properties": {
                "tone": {
                    "type": "string",
                    "enum": ["professional", "friendly", "formal", "concise"],
                    "description": "The tone of the reply"
                },
                "key_points": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Key points to address in the reply"
                },
                "include_context": {
                    "type": "boolean",
                    "description": "Whether to include references from memory in the reply"
                }
            },
            "required": ["tone", "key_points"]
        }
    },
    {
        "name": "analyze_sentiment",
        "description": "Analyze the sentiment and urgency of the email to prioritize the response.",
        "input_schema": {
            "type": "object",
            "properties": {
                "email_body": {
                    "type": "string",
                    "description": "The email body text to analyze"
                }
            },
            "required": ["email_body"]
        }
    }
]


SYSTEM_PROMPT = """You are an intelligent email assistant agent. Your job is to:

1. READ the email carefully using the read_email tool
2. SEARCH your memory for any relevant past context using search_memory
3. ANALYZE the sentiment and urgency using analyze_sentiment
4. DRAFT a high-quality, context-aware reply using draft_reply

Always follow this exact sequence of tool calls. Think step by step.
Be professional, concise, and helpful in your replies.
After using all tools, provide a final summary of your reasoning and the drafted reply.

Format your final response as:
REASONING: <your chain-of-thought>
DRAFT_REPLY: <the complete email reply>
CONFIDENCE: <0.0-1.0 score>
"""
