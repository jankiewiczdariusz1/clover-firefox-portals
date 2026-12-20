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

import json
from unittest.mock import Mock
cloud = dict(summary, op="luna", url="https://invalid.example", cookies="private", model="ignored")
with patch.object(local, "openai_key", return_value="not-a-key"), \
        patch.object(local.http.client, "HTTPSConnection") as remote:
    channel = remote.return_value
    reply = Mock(status=200)
    channel.getresponse.return_value = reply
    def output(text):
        reply.read.return_value = json.dumps({"status":"completed","output":[
            {"type":"message","content":[{"type":"output_text","text":text}]}]}).encode()
    output("Summary")
    assert local.handle(cloud)=={"text":"Summary","cut":False}
    remote.assert_called_once_with("api.openai.com",443,timeout=60)
    method,path,body,headers=channel.request.call_args.args
    payload=json.loads(body)
    assert method=="POST" and path=="/v1/responses"
    assert payload["model"]=="gpt-6-luna" and payload["store"] is False
    assert payload["reasoning"]=={"effort":"none"} and payload["max_output_tokens"]==650
    assert not any(key in payload for key in ["url","cookies","tools","metadata"])
    output('{"choice":"delete"}')
    assert local.handle(dict(goal,op="luna"))=={"choice":"none"}
    output('{"choice":"settings"}')
    assert local.handle(dict(goal,op="luna"))=={"choice":"settings"}
    reply.status=429
    assert local.handle(cloud)=={"error":"quota"}
    reply.status=302
    assert local.handle(cloud)=={"error":"unavailable"}
    remote.reset_mock()
    assert local.handle(dict(cloud,text="hasło: test"))=={"error":"sensitive"}
    for bad in (dict(cloud,lang="xx"),dict(cloud,text="a"*8001),dict(goal,op="luna",choices=["delete"])):
        try:
            local.handle(bad)
            raise AssertionError("Invalid input accepted")
        except (ValueError, KeyError):
            pass
    with patch.object(local,"api",fake):
        assert local.handle(summary)["text"]=="Summary"
    remote.assert_not_called()
print("OK · explicit cloud action, provider isolation, sensitive input and response validation")
