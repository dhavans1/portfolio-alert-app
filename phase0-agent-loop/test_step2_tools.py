"""Step 2 checks: tool definitions and run_tool. Run: pytest test_step2_tools.py -q"""
import json

from tools import REGISTRY, TOOLS, run_tool


def by_name(name):
    return next(t for t in TOOLS if t["name"] == name)


# ---------------------------------------------------------------- definitions
def test_three_tools_are_defined():
    assert {t["name"] for t in TOOLS} == {"get_positions", "get_quote", "get_news"}


def test_every_tool_has_a_real_description():
    for t in TOOLS:
        assert len(t.get("description", "")) >= 40, f"{t['name']}: description too thin for the model to use"


def test_every_schema_is_an_object():
    for t in TOOLS:
        assert t["input_schema"]["type"] == "object", t["name"]


def test_get_quote_requires_symbol():
    schema = by_name("get_quote")["input_schema"]
    assert schema["properties"]["symbol"]["type"] == "string"
    assert schema["required"] == ["symbol"]


def test_get_news_symbol_required_limit_optional():
    schema = by_name("get_news")["input_schema"]
    assert schema["required"] == ["symbol"]
    assert schema["properties"]["limit"]["type"] == "integer"


def test_registry_matches_tools():
    assert set(REGISTRY) == {t["name"] for t in TOOLS}
    assert all(callable(fn) for fn in REGISTRY.values())


# ---------------------------------------------------------------- run_tool
def test_success_returns_json_and_no_error():
    output, is_error = run_tool("get_quote", {"symbol": "NVDA"})
    assert is_error is False
    assert json.loads(output)["last"] == 131.60


def test_tool_with_no_input():
    output, is_error = run_tool("get_positions", {})
    assert is_error is False
    assert len(json.loads(output)) == 3


def test_unknown_tool_is_an_error_that_lists_real_tools():
    output, is_error = run_tool("get_weather", {"city": "Pittsburgh"})
    assert is_error is True
    assert "get_quote" in output, "tell the model which tools do exist"


def test_missing_argument_is_an_error():
    output, is_error = run_tool("get_quote", {})
    assert is_error is True


def test_unexpected_argument_is_an_error():
    output, is_error = run_tool("get_quote", {"symbol": "NVDA", "exchange": "NASDAQ"})
    assert is_error is True


def test_function_exception_is_an_error_with_its_message():
    output, is_error = run_tool("get_quote", {"symbol": "TSLA"})
    assert is_error is True
    assert "TSLA" in output, "pass the function's own message on; it tells the model what went wrong"


def test_simulated_outage_is_an_error(monkeypatch):
    monkeypatch.setenv("BROKEN_TOOLS", "get_quote")
    output, is_error = run_tool("get_quote", {"symbol": "NVDA"})
    assert is_error is True
    assert "timed out" in output


def test_never_raises_even_on_garbage():
    for name, tool_input in [("get_quote", {"symbol": None}), ("get_news", {"symbol": "NVDA", "limit": "x"}),
                             ("", {}), ("get_positions", {"extra": 1})]:
        output, is_error = run_tool(name, tool_input)  # must not raise
        assert is_error is True, (name, tool_input)
        assert isinstance(output, str)
