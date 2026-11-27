# Phase 0 learnings

Write in your own words, as if explaining to a colleague. Short is fine; vague isn't.
If you can't answer something, that's the part to ask about.

## Step 1: the first call
- What is `content`, and why is it a list instead of a string?
Content holds the response from the LLM model. It is an array of message blocks wherein each message block contains a particular type of content like text, tool usage etc.

It is a list since the each content is an object and there can be more than one type of object. For example, an object for text, an object for tool use, an object for thinking. And these can be sent together as part of the content array at once.

- What values can `stop_reason` have? Which one will matter most for an agent, and why?
1. end_turn - natural stoppage. The response was complete
2. pause_turn - turn took too long and paused.
3. max_tokens - model response exceeded provided max_tokens limit
4. stop_sequence - one of the user provided stop sequences is hit
5. refusal - stopped due to a potential policy violation
6. tool_use - Model stopped to request one or more tools. This matters the most to an agent as the model provides the tool_use content that the agent can use to invoke the specific tools and send the response back to the model for further processing.
7. model_context_window_exceeded - model's context window has exceeded and stopped

- What does `usage` count? Why will it grow on every turn of a loop?
usage determines the model usage wrt tokens. It is not only limited to user's input and api response tokens as there will be other processes like caching tokens that are also counted for the usage and billing purposes.
The model is stateless i.e. it doesn't store previous conversation. So, we need to send the previous conversation as input in every consecutive model invocation. Hence, the input tokens increase in each turn and the usage count as well.

- TODO 5 asked "What did I just ask you?" in a fresh request. What happened? What does
  "the API is stateless" mean for a multi-turn conversation?
The model didn't remember what was asked in previous request as the model doesn't store previous conversation. Every time the model is invoked, we need to provide the previous conversation to the model so that it can read the conversation and provide the response. It is upto the developer to build the agent that can provide previous conversation content in each model invocation to make it conversational.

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
