"""Structured output: the real Anthropic client against a fake API on this machine, plus the one-retry rule."""

import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest
from langchain_anthropic import ChatAnthropic
from langchain_core.exceptions import OutputParserException
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.runnables import RunnableLambda

from debate.agents import ask_structured
from debate.schemas import GateDecision, PointList
from tests.fakes import ScriptedModel

ASK = [SystemMessage(content="rules"), HumanMessage(content="question")]
GOOD = {"should_continue": False, "reason": "settled", "focus_for_next_round": ""}


def _points(strength):
    return {"points": [{"title": "t", "detail": "d", "evidence": "e", "source_urls": [], "strength": strength}]}


@pytest.fixture
def claude():
    """Returns (model, replies to serve, requests received). Loopback only, with a placeholder key."""
    replies, requests = [], []

    class FakeAPI(BaseHTTPRequestHandler):
        def do_POST(self):
            requests.append(json.loads(self.rfile.read(int(self.headers["content-length"]))))
            body = json.dumps({
                "id": "msg_1", "type": "message", "role": "assistant", "model": "fake", "stop_reason": "end_turn",
                "stop_sequence": None, "usage": {"input_tokens": 1, "output_tokens": 1},
                "content": [{"type": "thinking", "thinking": "hmm", "signature": "s"},
                            {"type": "text", "text": json.dumps(replies.pop(0))}],
            }).encode()
            self.send_response(200)
            self.send_header("content-type", "application/json")
            self.send_header("content-length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *args):
            pass

    server = HTTPServer(("127.0.0.1", 0), FakeAPI)
    threading.Thread(target=server.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True).start()
    model = ChatAnthropic(
        model="claude-sonnet-5-5", api_key="placeholder", base_url=f"http://127.0.0.1:{server.server_port}",
        max_tokens=1000, max_retries=0,
    )
    yield model, replies, requests
    server.shutdown()
    server.server_close()


def test_claude_gets_a_json_schema_and_no_forced_tool(claude):
    model, replies, requests = claude
    replies.append(GOOD)
    decision = ask_structured(model, GateDecision, ASK)
    assert decision == GateDecision(**GOOD)  # parsed even though a thinking block comes first
    assert requests[0]["output_config"]["format"]["type"] == "json_schema"
    assert "tools" not in requests[0] and "tool_choice" not in requests[0]


def test_out_of_range_score_is_retried_once_with_the_reason(claude):
    model, replies, requests = claude
    replies += [_points(11), _points(10)]
    assert ask_structured(model, PointList, ASK).points[0].strength == 10
    assert len(requests) == 2
    assert "did not fit the required format" not in json.dumps(requests[0])
    assert "did not fit the required format" in json.dumps(requests[1])


def test_second_bad_reply_raises_instead_of_looping(claude):
    model, replies, requests = claude
    replies += [_points(11), _points(0), _points(5)]
    with pytest.raises(OutputParserException):
        ask_structured(model, PointList, ASK)
    assert len(requests) == 2


class RecordingModel(ScriptedModel):
    def with_structured_output(self, schema, **kwargs):
        self.shared["kwargs"] = kwargs
        return RunnableLambda(lambda _: self.shared["replies"].pop(0))


def test_other_providers_keep_their_own_default_method():
    model = RecordingModel(shared={"replies": [GateDecision(**GOOD)]})
    ask_structured(model, GateDecision, ASK)
    assert model.shared["kwargs"] == {}


def test_missing_reply_counts_as_a_bad_reply():
    model = RecordingModel(shared={"replies": [None, GateDecision(**GOOD)]})
    assert ask_structured(model, GateDecision, ASK) == GateDecision(**GOOD)
    with pytest.raises(OutputParserException):
        ask_structured(RecordingModel(shared={"replies": [None, None]}), GateDecision, ASK)
