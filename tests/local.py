"""No model, microphone, system bus or network needed."""
from pathlib import Path
import sys
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "native-host"))
import local

def fake(path, body=None):
    if path == "tags":
        return {"models": [{"name": local.MODEL, "size": 4_000_000_000}]}
    assert body["model"] == local.MODEL and body["stream"] is False
    if path == "chat":
        assert "test" in body["messages"][1]["content"]
        return {"done": True, "message": {"content": "Summary"}}
    assert path == "generate" and body["format"]["properties"]["choice"]["enum"] == ["settings", "none"]
    return {"done": True, "response": '{"choice":"delete"}'}

summary = {"op": "ai", "task": "summary", "text": "test", "lang": "pl"}
goal = {"op": "ai", "task": "guide", "text": "test", "choices": ["settings"]}
with patch.object(local, "api", fake):
    assert local.handle(summary) == {"text": "Summary", "cut": False}
    assert local.handle(goal) == {"choice": "none"}
    for bad in [{"op": "click"}, {"op": "pdf", "data": "YWJj"}, dict(goal, choices=["delete"]),
                dict(summary, lang="unknown"), dict(summary, text="x"*8001), dict(summary, task="run")]:
        try:
            local.handle(bad)
            raise AssertionError("Unexpected operation accepted")
        except (ValueError, KeyError):
            pass
with patch.object(local, "api", return_value={"models": [
        {"name": local.MODEL, "remote_host": "example.org", "size": 4_000_000_000}]}) as calls:
    try:
        local.handle(summary)
        raise AssertionError("Remote model accepted")
    except ValueError:
        calls.assert_called_once_with("tags")
print("OK · local tasks, untrusted model answers and remote model refusal")
