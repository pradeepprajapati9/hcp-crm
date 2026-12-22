"""The chat panel renders raw text, so no markdown may survive _plain()."""
from app.graph.agent import _plain

SAMPLE = """Here's what we have on Dr. Rao (interaction #1):

- **Interaction type:** Meeting
- **Sentiment:** Positive

| ID | Type |
|----|------|
| 1 | Meeting |

## Notes
Use `CardioX` here."""


def test_plain():
    out = _plain(SAMPLE)
    assert "**" not in out and "`" not in out
    assert "|----|------|" not in out          # separator row dropped
    assert "## Notes" not in out and "Notes" in out
    assert "Interaction type: Meeting" in out  # content survives
    assert "| 1 | Meeting |" in out            # real data rows kept
    assert _plain("plain text") == "plain text"
    print("plain self-check OK")


if __name__ == "__main__":
    test_plain()
