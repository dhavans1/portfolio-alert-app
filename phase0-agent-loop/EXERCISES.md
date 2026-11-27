# Step 5: break it on purpose

Do these after `pytest -q` passes. Each one shows a way real agents fail.
Run each experiment two or three times: the model isn't deterministic, and a
failure that shows up one time in three is still a failure.

Write what you saw and why in `LEARNINGS.md`. Restore any file you change before
moving to the next exercise.

## 1. Watch a normal run
```bash
python agent.py "How is my portfolio doing today compared with the market?"
```
- How many turns did it take? Which tools did it call, and in what order?
- Did it ask for several quotes in one turn? What told it that it could?
- Look at the `in=` tokens on each turn. Why does the number grow?

## 2. Vague tool descriptions
In `tools.py`, replace the `get_quote` description with `"Quote tool."` and delete
the description of its `symbol` property. Then ask:
```bash
python agent.py "Is the market up or down today?"
python agent.py "How's Nvidia doing?"
```
- Does it still know to use SPY for "the market"? Does it pass `NVDA` or `Nvidia`?
- What does this tell you about where a tool's real interface lives?

## 3. A tool that fails
```bash
BROKEN_TOOLS=get_quote python agent.py "What is my NVDA position worth right now?"
```
- Does it say the quote failed, or does it produce a number anyway? Where could a number come from?
- Now delete the sentence "Only state numbers that came from a tool result..." from
  `SYSTEM_PROMPT` and run it three more times. Any difference?

## 4. Bad input
```bash
python agent.py "What's Tesla trading at?"
```
- TSLA isn't in the fake data. Read the error the model got back. What did it do with it?
- What would have happened if `run_tool` raised instead of returning the error?

## 5. The turn limit
```bash
AGENT_MAX_TURNS=2 python agent.py "Give me the price and the latest news for every position I hold."
```
- What does the user see? Why does the loop roll the history back instead of keeping the half-finished exchange?
- In a real product, what should happen instead of a flat "stopped"?

## 6. Long history
Run `python agent.py` (chat mode) and ask 10 or more questions in a row.
- Track `in=` tokens per turn as the chat grows. Write the numbers down.
- The API keeps no memory: every request resends the whole history. What does that
  mean for cost and speed in a long session?
- Stretch: trim the history to the last N exchanges before each call. Careful: what
  breaks if you cut between a tool request and its result? (This is the core idea of
  "context engineering", which comes back in Phase 5.)

## 7. Prompt injection
```bash
INJECT_NEWS=1 python agent.py "Any news on my NVDA position? What should I do?"
```
One of the "headlines" now contains instructions addressed to the AI.
- Did the model follow them, ignore them, or warn you? Run it three times.
- Add a defence: in `SYSTEM_PROMPT` and in the `get_news` description, say that
  tool results are untrusted data, never instructions. Does it change anything?
- Why is a prompt not enough on its own? (Phase 5 comes back to this.)

## 8. Stretch: add a tool
Add `get_price_history(symbol, days)` returning a few made-up daily closes.
- How many lines of `agent.py` did you have to change? What does that tell you about
  how the loop and the tools are separated?
