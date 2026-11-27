"""
Steps 3 and 4: the agent loop. No framework.

This file is the "harness": the code around the model that turns a single
question-and-answer API into something that can act, look at the result and
act again.

Docs: Tool use -> https://platform.claude.com/docs/en/agents-and-tools/tool-use/overview
      Handling tool calls and errors -> https://platform.claude.com/docs/en/agents-and-tools/tool-use/handle-tool-calls
Check: pytest test_step3_loop.py -q        (step 3)
       pytest test_step4_guardrails.py -q  (step 4)
Run:   python agent.py "How is my portfolio doing today compared with the market?"
       python agent.py                      (chat mode: history is kept between questions)
"""
import os
import sys
from dataclasses import dataclass

import anthropic

from tools import TOOLS, run_tool

from dotenv import load_dotenv

load_dotenv() # Load Anthropic API Key from .env file

MODEL = os.environ.get("AGENT_MODEL", "claude-sonnet-5-5")
MAX_TURNS = int(os.environ.get("AGENT_MAX_TURNS", "8"))

SYSTEM_PROMPT = (
    "You are a read-only portfolio assistant. Answer questions about the user's "
    "positions and stock prices using the tools. Only state numbers that came from "
    "a tool result; if a tool fails, say what failed instead of guessing. "
    "Keep answers short and concrete."
)


@dataclass
class AgentResult:
    answer: str        # the model's final text
    stop_reason: str   # why it stopped: "end_turn", "max_tokens", "max_turns", ...
    turns: int         # how many model calls it took
    input_tokens: int = 0    # summed across all turns
    output_tokens: int = 0   # summed across all turns


# ===================================================================
# YOUR CODE STARTS HERE
# ===================================================================
def run_agent(prompt, messages=None, client=None, max_turns=MAX_TURNS, verbose=True) -> AgentResult:
    """Answer one user prompt, calling tools as many times as the model needs.

    Arguments:
      prompt     the user's question
      messages   the conversation history (a list). If given, add to it in place,
                 so the caller can pass the same list again for the next question.
                 If None, start a new list.
      client     an anthropic.Anthropic() instance. If None, create one.
                 (Tests pass a fake client here, so always use this one.)
      max_turns  the most model calls allowed for this one prompt
      verbose    print a log of each turn

    Step 3 requirements (test_step3_loop.py):
      - Every model call sends MODEL, SYSTEM_PROMPT, TOOLS and the full messages list.
      - When the model asks for tools, run every one it asked for and send all the
        results back, each linked to the request it answers.
      - When the model stops asking for tools, return its text as the answer.
      - Sum input and output tokens across turns.
      - The history must stay valid for the next question.

    Step 4 requirements (test_step4_guardrails.py):
      - A failing tool must not stop the loop: the model gets the error and carries on.
      - Never make more than max_turns model calls. If the limit is hit, return
        stop_reason "max_turns", and leave the history exactly as it was before
        this prompt.
      - If the API call raises, leave the history as it was before this prompt,
        then let the exception propagate.
      - With verbose=True, print one line per turn (turn number, stop_reason,
        tokens) and one line per tool call (name, input, clipped result).

    Before writing code: draw the loop on paper. What goes into messages, in
    what order, with which role, on each turn?
    """
    raise NotImplementedError("Step 3: write the loop")


# ===================================================================
# Command line (given)
# ===================================================================
def _report(result: AgentResult) -> None:
    print(f"\nassistant> {result.answer}")
    print(f"   [{result.stop_reason} · {result.turns} turn(s) · "
          f"{result.input_tokens} in / {result.output_tokens} out tokens]")


def main() -> None:
    if len(sys.argv) > 1:
        _report(run_agent(" ".join(sys.argv[1:])))
        return

    print(f"Chat mode ({MODEL}). History is kept between questions. Type 'quit' to exit.")
    history: list = []
    while True:
        try:
            prompt = input("\nyou> ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if prompt.lower() in {"quit", "exit"}:
            break
        if not prompt:
            continue
        try:
            _report(run_agent(prompt, messages=history))
        except anthropic.AnthropicError as e:
            print(f"API error: {e}")
        print(f"   history: {len(history)} messages")


if __name__ == "__main__":
    main()
