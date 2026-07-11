import json

from langchain_groq import ChatGroq

from ..config import GROQ_API_KEY, GROQ_MODEL

_llm = None


def get_llm(temperature: float = 0.2):
    """Lazily build a ChatGroq client (Groq gemma2-9b-it by default)."""
    global _llm
    if _llm is None:
        _llm = ChatGroq(
            model=GROQ_MODEL,
            api_key=GROQ_API_KEY,
            temperature=temperature,
        )
    return _llm


EXTRACT_PROMPT = """You are a medical CRM assistant. From the rep's raw notes about a \
meeting with a Healthcare Professional (HCP), extract structured data.

Raw notes:
\"\"\"{notes}\"\"\"

Return ONLY valid JSON with these keys:
- "summary": a concise 1-2 sentence professional summary
- "sentiment": one of "Positive", "Neutral", "Negative"
- "key_topics": comma-separated key entities/topics (drugs, conditions, concerns)
- "products_discussed": comma-separated product/drug names mentioned (empty string if none)
- "follow_up": any follow-up action mentioned (empty string if none)

JSON:"""


def enrich_notes(notes: str) -> dict:
    """Use the LLM to summarize + extract entities from raw notes.

    Falls back to a plain summary if the model output isn't clean JSON, so the
    tool never hard-fails on an interaction log.
    """
    if not notes or not notes.strip():
        return {}
    try:
        llm = get_llm()
        resp = llm.invoke(EXTRACT_PROMPT.format(notes=notes))
        text = resp.content.strip()
        # strip markdown code fences if present
        if text.startswith("```"):
            text = text.split("```")[1]
            if text.startswith("json"):
                text = text[4:]
        data = json.loads(text)
        return {
            "summary": data.get("summary", "").strip(),
            "sentiment": data.get("sentiment", "Neutral").strip(),
            "key_topics": data.get("key_topics", "").strip(),
            "products_discussed": data.get("products_discussed", "").strip(),
            "follow_up": data.get("follow_up", "").strip(),
        }
    except Exception as e:  # noqa: BLE001
        return {"summary": notes[:240], "sentiment": "Neutral", "_error": str(e)}
