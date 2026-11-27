# Phase 0 learnings

Write in your own words, as if explaining to a colleague. Short is fine; vague isn't.
If you can't answer something, that's the part to ask about.

## Step 1: the first call
- What is `content`, and why is it a list instead of a string?
- What values can `stop_reason` have? Which one will matter most for an agent, and why?
- What does `usage` count? Why will it grow on every turn of a loop?
- TODO 5 asked "What did I just ask you?" in a fresh request. What happened? What does
  "the API is stateless" mean for a multi-turn conversation?

## Step 2: tools
- The model never runs a tool. So what does "tool calling" actually mean?
- What did you put in each description, and why?
- Why does `run_tool` return errors instead of raising them?

## Step 3: the loop
- Draw the messages list after a two-tool, three-turn run. Role of each message?
- Why must every `tool_result` carry a `tool_use_id`?
- Why do parallel tool results go back in one message, not one each?
- How does your loop know it's finished?

## Step 4: guard rails
- Why `max_turns`? What could happen without it?
- Why roll history back on a failure instead of keeping what's there?
- What does your log let you see that the final answer doesn't?

## Step 5: exercises
For each: what happened, why, and what you'd change in a real product.

1. Normal run:
2. Vague descriptions:
3. Failing tool:
4. Bad input:
5. Turn limit:
6. Long history (include your token numbers):
7. Prompt injection:
8. Added tool (optional):

## Explain it back (step 6)
Answer out loud first, then write it down.
1. What is an agent? What is a harness? Where does one end and the other begin?
2. Walk through one question end to end, from user input to final answer.
3. What decides which tool gets called: your code or the model? Prove it from your logs.
4. Name three ways this agent can fail, and what guards against each.
5. If you were given a new problem tomorrow, say "an agent that triages support emails",
   what would you build first, and what would its tools be?
