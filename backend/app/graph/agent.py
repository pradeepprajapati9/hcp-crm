"""LangGraph ReAct agent wiring the 5 tools to the Groq LLM."""
from langgraph.prebuilt import create_react_agent
from langchain_core.messages import HumanMessage, SystemMessage

from .llm import get_llm
from .tools import ALL_TOOLS

SYSTEM_PROMPT = (
    "You are an AI assistant for a pharma/medical CRM. Reps talk to you to log "
    "and manage their interactions with Healthcare Professionals (HCPs). "
    "Use the available tools to log new interactions, edit existing ones, look "
    "them up, list/search, or delete. When a rep describes a meeting, call "
    "log_interaction with the HCP name and raw notes. Always confirm what you "
    "did in a short, friendly sentence and mention the interaction id. "
    # The panel renders replies as raw text (white-space: pre-wrap), so markdown
    # arrives as literal pipes and asterisks - and a table never fits the column.
    "Reply in plain conversational sentences. The chat panel renders raw text, "
    "so never use markdown tables, pipes, asterisks or headings."
)

_agent = None


def get_agent():
    global _agent
    if _agent is None:
        _agent = create_react_agent(get_llm(), ALL_TOOLS)
    return _agent


def run_agent(message: str) -> dict:
    """Run one turn of the agent and return reply text + any tool calls made."""
    agent = get_agent()
    result = agent.invoke(
        {"messages": [SystemMessage(content=SYSTEM_PROMPT), HumanMessage(content=message)]}
    )
    messages = result["messages"]
    reply = messages[-1].content if messages else ""

    tool_calls = []
    for m in messages:
        for tc in getattr(m, "tool_calls", None) or []:
            tool_calls.append({"tool": tc.get("name"), "args": tc.get("args")})

    return {"reply": reply, "tool_calls": tool_calls}
