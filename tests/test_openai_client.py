"""Exercise the real OpenAI-compatible client against a local fake server (no network)."""
import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest

pytest.importorskip("openai")
from eqbench.llm import OpenAICompatLLM  # noqa: E402

STATE = {"calls": 0, "fail_first": True, "bodies": []}


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        STATE["bodies"].append(body)
        STATE["calls"] += 1
        if STATE["fail_first"]:
            STATE["fail_first"] = False
            self.send_response(429)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(b'{"error":{"message":"rate limited"}}')
            return
        n = body.get("n", 1)
        choices = [{"index": i, "finish_reason": "stop",
                    "message": {"role": "assistant", "content": f"<think>hidden {i}</think>FINAL ANSWER: {i}"}}
                   for i in range(n)]
        out = {"id": "x", "object": "chat.completion", "created": 0, "model": body["model"], "choices": choices,
               "usage": {"prompt_tokens": 11, "completion_tokens": 7 * n, "total_tokens": 11 + 7 * n}}
        data = json.dumps(out).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


@pytest.fixture(scope="module")
def server():
    s = HTTPServer(("127.0.0.1", 0), H)
    t = threading.Thread(target=s.serve_forever, daemon=True)
    t.start()
    yield f"http://127.0.0.1:{s.server_port}/v1"
    s.shutdown()


def test_client_retry_n_and_think(server):
    llm = OpenAICompatLLM("qwen-test", base_url=server, api_key="x", max_attempts=3)
    assert llm.provider == "openai-compatible" and llm.supports_n
    r = llm.chat([{"role": "user", "content": "hi"}], 50, 0.2, n=3, seed=4)
    assert len(r.samples) == 3
    assert all(s.text.startswith("FINAL ANSWER") and s.hidden_reasoning > 0 for s in r.samples)
    assert STATE["calls"] == 2  # one 429 + one success
    b = STATE["bodies"][-1]
    assert b["max_tokens"] == 50 and b["n"] == 3 and b["seed"] == 4
    assert b["chat_template_kwargs"] == {"enable_thinking": False}


def test_repeat_limit_strips_response_format_and_bumps_seed(monkeypatch):
    import eqbench.llm as llm_mod

    monkeypatch.setattr(llm_mod.time, "sleep", lambda *a, **k: pytest.fail("unexpected backoff sleep on repeat limit"))
    seen = []

    class RepeatErr(Exception):
        status_code = 500

    class Resp:
        def __init__(self, txt):
            self.choices = [type("C", (), {"finish_reason": "stop", "message": type("M", (), {"content": txt})()})()]
            self.usage = type("U", (), {"prompt_tokens": 5, "completion_tokens": 5, "total_tokens": 10})()

    def fake_create(**kw):
        seen.append(dict(kw))
        # Call 1 has response_format -> fail; Call 2 has response_format stripped -> fail once to force seed bump;
        # Call 3 has bumped seed -> succeed.
        if len(seen) < 3:
            raise RepeatErr("Error code: 500 - {'error': {'message': 'prediction aborted, token repeat limit reached'}}")
        return Resp("OK")

    llm = OpenAICompatLLM("llama3.2:latest", base_url="http://localhost:11434/v1", api_key="ollama", max_attempts=8)
    monkeypatch.setattr(llm.client.chat.completions, "create", fake_create)
    r = llm.chat([{"role": "user", "content": "hi"}], 50, 0.2, seed=10, json_mode=True)
    assert r.samples[0].text == "OK"
    assert len(seen) == 3
    assert "response_format" in seen[0] and seen[0]["seed"] == 10
    assert "response_format" not in seen[1] and seen[1]["seed"] == 10
    assert "response_format" not in seen[2] and seen[2]["seed"] == (10 + 1 + 1) % (2 ** 31)

    # Persistent repeat limit without response_format caps at 3 fast retries (4 total calls) instead of 8.
    seen.clear()

    def always_repeat(**kw):
        seen.append(dict(kw))
        raise RepeatErr("token repeat limit reached")

    monkeypatch.setattr(llm.client.chat.completions, "create", always_repeat)
    with pytest.raises(RepeatErr):
        llm.chat([{"role": "user", "content": "hi"}], 50, 0.2, seed=0, json_mode=False)
    assert [c["seed"] for c in seen] == [0, 1, 3, 6]
