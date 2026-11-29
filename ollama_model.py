# ollama_model.py
# Author: Fouzan Haider

from ollama import ResponseError, chat

MAX_MESSAGES = 20


class OllamaModel:
    """Connect the chatbot to a local Ollama model."""

    def __init__(self, model_name):
        self.model_name = model_name

    def reply(self, instructions, history):
        """Return a text response using the original Week 11 interface."""
        messages = [{"role": "system", "content": instructions}]
        messages.extend(history)

        try:
            response = chat(
                model=self.model_name,
                messages=messages,
            )
        except (ConnectionError, ResponseError):
            return None

        return response.message.content

    def decide(self, instructions, history, tools):
        """Return either a text reply or a request to use a tool."""
        messages = [{"role": "system", "content": instructions}]

        for entry in history[-MAX_MESSAGES:]:
            if entry["role"] == "tool":
                messages.append(
                    {
                        "role": "assistant",
                        "tool_calls": [
                            {
                                "function": {
                                    "name": entry["tool_name"],
                                    "arguments": entry["arguments"],
                                }
                            }
                        ],
                    }
                )
                messages.append(
                    {
                        "role": "tool",
                        "name": entry["tool_name"],
                        "content": entry["content"],
                    }
                )
            else:
                messages.append(entry)

        try:
            response = chat(
                model=self.model_name,
                messages=messages,
                tools=tools,
            )
        except (ConnectionError, ResponseError):
            return None

        tool_calls = response.message.tool_calls

        if tool_calls:
            call = tool_calls[0]
            return {
                "tool": call.function.name,
                "arguments": call.function.arguments,
            }

        return {"text": response.message.content}
