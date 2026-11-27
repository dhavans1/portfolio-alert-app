"""
A scripted fake model, used by the tests instead of the real API.

Worth reading. Agents are hard to test because the model gives different answers
on every run. The fix is to replace the model with a script, so the harness's own
logic can be checked exactly, for free, in milliseconds. Phase 5 builds on this.

The fake returns real SDK objects (Message, TextBlock, ToolUseBlock), so your
code sees exactly what it would see from the API.
"""
from anthropic.types import Message, TextBlock, ToolUseBlock, Usage


def text(t: str) -> TextBlock:
    return TextBlock(type="text", text=t)


def tool(id: str, name: str, **tool_input) -> ToolUseBlock:
    return ToolUseBlock(type="tool_use", id=id, name=name, input=tool_input)


def reply(stop_reason: str, *blocks, input_tokens: int = 100, output_tokens: int = 20) -> Message:
    return Message(
        id="msg_fake", type="message", role="assistant", model="fake-model",
        content=list(blocks), stop_reason=stop_reason, stop_sequence=None,
        usage=Usage(input_tokens=input_tokens, output_tokens=output_tokens),
    )


class FakeClient:
    """Stands in for anthropic.Anthropic(). Plays back scripted replies in order.

    A script item can be a Message (returned) or an Exception (raised). After the
    script runs out, the last item repeats.
    """

    def __init__(self, *script):
        self.script = list(script)
        self.calls = []          # kwargs of every create() call
        self.sent_messages = []  # snapshot of `messages` at the time of each call
        self.messages = self     # so `client.messages.create(...)` works

    def create(self, **kwargs):
        self.calls.append(kwargs)
        self.sent_messages.append(list(kwargs.get("messages", [])))
        item = self.script.pop(0) if len(self.script) > 1 else self.script[0]
        if isinstance(item, BaseException):
            raise item
        return item
