"""
Step 1: one plain call to Claude. No tools, no loop.

Goal: see the raw shape of a response. Three fields in it are what every agent
loop is built on. Your job is to find them and understand them.

Docs: Messages API -> https://platform.claude.com/docs/en/api/messages
Run:  python step1_first_call.py
"""
import os

import anthropic

MODEL = os.environ.get("AGENT_MODEL", "claude-sonnet-5-5")

# TODO 1: Create a client. It reads ANTHROPIC_API_KEY from your environment.

# TODO 2: Send one user message, for example:
#         "In two sentences: what makes a program an agent rather than a chatbot?"
#         Use MODEL and max_tokens=300.

# TODO 3: Print just the answer text.

# TODO 4: Print the whole raw response as JSON and read it top to bottom.
#         Hint: the SDK's response objects are pydantic models.

# TODO 5 (2 minutes): Send a second request that asks "What did I just ask you?"
#         without including the first exchange. What happens, and why?

# Then answer the Step 1 questions in LEARNINGS.md.
