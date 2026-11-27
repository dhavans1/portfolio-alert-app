"""Step 3 checks: the loop. Run: pytest test_step3_loop.py -q

Every test uses FakeClient (see fakes.py), so no API key or credit is needed.
"""
import json

import agent
import tools
from agent import run_agent
from fakes import FakeClient, reply, text, tool


def roles(messages):
    return [m["role"] for m in messages]


def blocks(message):
    """A message's content as a list of dicts, whether you stored SDK objects or dicts."""
    content = message["content"]
    if isinstance(content, str):
        return [{"type": "text", "text": content}]
    return [b if isinstance(b, dict) else b.model_dump() for b in content]


# ---------------------------------------------------------------- basics
def test_answer_without_tools():
    client = FakeClient(reply("end_turn", text("Hello!")))
    result = run_agent("hi", client=client, verbose=False)
    assert result.answer == "Hello!"
    assert result.stop_reason == "end_turn"
    assert result.turns == 1


def test_each_call_sends_model_system_prompt_tools_and_history():
    client = FakeClient(reply("end_turn", text("ok")))
    run_agent("hi", client=client, verbose=False)
    call = client.calls[0]
    assert call["model"] == agent.MODEL
    assert call["system"] == agent.SYSTEM_PROMPT
    assert call["tools"] == tools.TOOLS
    assert "max_tokens" in call
    assert roles(client.sent_messages[0]) == ["user"]


# ---------------------------------------------------------------- tool round trip
def test_tool_result_goes_back_linked_to_its_request():
    client = FakeClient(
        reply("tool_use", text("Let me check."), tool("toolu_1", "get_quote", symbol="NVDA")),
        reply("end_turn", text("NVDA is at 131.60.")),
    )
    result = run_agent("What's NVDA at?", client=client, verbose=False)

    assert result.answer == "NVDA is at 131.60."
    assert result.turns == 2

    second = client.sent_messages[1]
    assert roles(second) == ["user", "assistant", "user"], "user, then the model's turn, then the tool results"
    assert any(b["type"] == "tool_use" for b in blocks(second[1])), "keep the model's tool request in history"

    results = blocks(second[2])
    assert len(results) == 1
    assert results[0]["type"] == "tool_result"
    assert results[0]["tool_use_id"] == "toolu_1", "each result must name the request it answers"
    assert json.loads(results[0]["content"])["last"] == 131.60


def test_parallel_tool_calls_answered_in_one_message():
    client = FakeClient(
        reply("tool_use", tool("toolu_a", "get_quote", symbol="AAPL"), tool("toolu_b", "get_quote", symbol="SPY")),
        reply("end_turn", text("done")),
    )
    run_agent("AAPL vs market?", client=client, verbose=False)

    second = client.sent_messages[1]
    assert roles(second) == ["user", "assistant", "user"], "both results go in ONE user message"
    ids = [b["tool_use_id"] for b in blocks(second[2])]
    assert ids == ["toolu_a", "toolu_b"]


def test_several_rounds_of_tools():
    client = FakeClient(
        reply("tool_use", tool("t1", "get_positions")),
        reply("tool_use", tool("t2", "get_quote", symbol="NVDA")),
        reply("end_turn", text("summary")),
    )
    result = run_agent("portfolio?", client=client, verbose=False)
    assert result.turns == 3
    assert roles(client.sent_messages[2]) == ["user", "assistant", "user", "assistant", "user"]


def test_tokens_are_summed_across_turns():
    client = FakeClient(
        reply("tool_use", tool("t1", "get_positions"), input_tokens=100, output_tokens=20),
        reply("end_turn", text("ok"), input_tokens=250, output_tokens=40),
    )
    result = run_agent("portfolio?", client=client, verbose=False)
    assert (result.input_tokens, result.output_tokens) == (350, 60)


# ---------------------------------------------------------------- history
def test_history_is_kept_between_questions():
    history = []
    client = FakeClient(reply("end_turn", text("first answer")), reply("end_turn", text("second answer")))
    run_agent("first question", messages=history, client=client, verbose=False)
    run_agent("second question", messages=history, client=client, verbose=False)

    sent = client.sent_messages[1]
    assert roles(sent) == ["user", "assistant", "user"]
    assert blocks(sent[1])[0]["text"] == "first answer"
    assert len(history) == 4


def test_fresh_history_each_time_when_none_given():
    client = FakeClient(reply("end_turn", text("a")), reply("end_turn", text("b")))
    run_agent("one", client=client, verbose=False)
    run_agent("two", client=client, verbose=False)
    assert len(client.sent_messages[1]) == 1, "a new conversation must not see the previous one"
