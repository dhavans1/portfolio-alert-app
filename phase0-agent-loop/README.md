# Phase 0: a hand-written agent loop

**Goal:** understand what a harness is by building one yourself, with no framework.
By the end you can explain, without notes, exactly what happens between a user's
question and an agent's answer, and why each piece exists.

**Time:** 10–12 hours over one to two weeks.

## How this works

You write the code. The kit gives you everything else:

| You get | You write |
|---|---|
| Fake portfolio data and the tool functions | Your first API call (`step1_first_call.py`) |
| Tests that check your work without showing the solution | Two tool schemas, the registry and `run_tool` (`tools.py`) |
| Skeletons with TODOs and requirements | The agent loop and its guard rails (`agent.py`) |
| A scripted fake model for testing (`fakes.py`) | Your notes, in your own words (`LEARNINGS.md`) |

For each step:
1. Read the concept explanation Claude gives you in chat for that step.
2. Write the code.
3. Run that step's tests until they pass.
4. Answer that step's questions in `LEARNINGS.md`.
5. Paste your code to Claude for review before moving on.

**When you're stuck:** ask for a hint. You'll get the smallest one that unblocks you.
A full solution only if you've been stuck over 30 minutes and ask for it directly.

## Setup (step 1, about 1 hour)

1. Python 3.11 or newer: `python3 --version`
2. In this folder:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```
3. Get an API key at https://platform.claude.com (API Keys) and add a little credit.
   The tests never call the API. Only running the scripts does, and Phase 0 uses
   very few tokens. Every turn prints its token count, so you can see what you spend.
4. Put the key in your shell, not in a file you might commit:
   ```bash
   export ANTHROPIC_API_KEY="sk-ant-..."
   ```
5. Optional: experiments are cheaper on a smaller model:
   `export AGENT_MODEL=claude-haiku-5-5` (the default is `claude-sonnet-5-5`).

## The steps

| Step | File | Check with | Hours |
|---|---|---|---|
| 1. First call; read the raw response | `step1_first_call.py` | Run it | 1 |
| 2. Tools: schemas, descriptions, dispatch | `tools.py` | `pytest test_step2_tools.py -q` | 2 |
| 3. The loop | `agent.py` | `pytest test_step3_loop.py -q` | 3–4 |
| 4. Guard rails: errors, turn limit, logging | `agent.py` | `pytest test_step4_guardrails.py -q` | 2 |
| 5. Break it on purpose | `EXERCISES.md` | Your notes | 2 |
| 6. Explain it back, interview style | `LEARNINGS.md` | Claude | 0.5 |

Once step 3 passes, run the real thing:
```bash
python agent.py "How is my portfolio doing today compared with the market?"
python agent.py        # chat mode: history is kept between questions
```

## Done when

- `pytest -q` shows 30 passed.
- Every exercise in `EXERCISES.md` has notes in `LEARNINGS.md`.
- You can answer the "Explain it back" questions out loud without opening the code.

## Rule for this whole project

The app is read-only. Nothing in any phase places a trade.
