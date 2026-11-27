"""Step 4 checks: guard rails. Run: pytest test_step4_guardrails.py -q"""
import pytest

from agent import run_agent
from fakes import FakeClient, reply, text, tool


class APIDown(Exception):
    """Stands in for a network or API failure."""


def tool_results(message):
    return [b for b in message["content"] if isinstance(b, dict) and b.get("type") == "tool_result"]


# ---------------------------------------------------------------- tool errors
def test_failing_tool_does_not_stop_the_loop():
    client = FakeClient(
        reply("tool_use", tool("t1", "get_quote", symbol="TSLA")),
        reply("end_turn", text("I couldn't find a quote for TSLA.")),
    )
    result = run_agent("TSLA price?", client=client, verbose=False)
    assert result.stop_reason == "end_turn"
    [res] = tool_results(client.sent_messages[1][2])
    assert res["is_error"] is True, "tell the model the call failed, so it doesn't treat the error as data"
    assert "TSLA" in res["content"]


def test_successful_tool_is_not_marked_as_error():
    client = FakeClient(reply("tool_use", tool("t1", "get_quote", symbol="NVDA")), reply("end_turn", text("ok")))
    run_agent("NVDA?", client=client, verbose=False)
    [res] = tool_results(client.sent_messages[1][2])
    assert res.get("is_error", False) is False


# ---------------------------------------------------------------- turn limit
def test_turn_limit_stops_a_model_that_never_finishes():
    client = FakeClient(reply("tool_use", tool("t1", "get_positions")))  # asks for tools forever
    result = run_agent("loop forever", client=client, max_turns=3, verbose=False)
    assert result.stop_reason == "max_turns"
    assert result.turns == 3
    assert len(client.calls) == 3, "never more model calls than max_turns"


def test_turn_limit_leaves_history_as_it_was():
    history = [{"role": "user", "content": "earlier"}, {"role": "assistant", "content": "earlier answer"}]
    before = list(history)
    client = FakeClient(reply("tool_use", tool("t1", "get_positions")))
    run_agent("loop forever", messages=history, client=client, max_turns=2, verbose=False)
    assert history == before, "a half-finished exchange would break the next question"


# ---------------------------------------------------------------- API failures
def test_api_error_on_first_call_propagates_and_history_is_unchanged():
    history = []
    client = FakeClient(APIDown("API down"))
    with pytest.raises(APIDown):
        run_agent("hi", messages=history, client=client, verbose=False)
    assert history == []


def test_api_error_mid_loop_rolls_history_back():
    history = []
    client = FakeClient(reply("tool_use", tool("t1", "get_positions")), APIDown("API down"))
    with pytest.raises(APIDown):
        run_agent("portfolio?", messages=history, client=client, verbose=False)
    assert history == [], "a tool request with no answer left in history makes every later call fail"


# ---------------------------------------------------------------- logging
def test_verbose_logs_turns_and_tool_calls(capsys):
    client = FakeClient(reply("tool_use", tool("t1", "get_quote", symbol="NVDA")), reply("end_turn", text("ok")))
    run_agent("NVDA?", client=client, verbose=True)
    out = capsys.readouterr().out
    for expected in ("tool_use", "end_turn", "get_quote", "NVDA", "131.6"):
        assert expected in out, f"log should mention {expected!r}"


def test_quiet_when_not_verbose(capsys):
    client = FakeClient(reply("tool_use", tool("t1", "get_quote", symbol="NVDA")), reply("end_turn", text("ok")))
    run_agent("NVDA?", client=client, verbose=False)
    assert capsys.readouterr().out == ""
