import json

from openai import OpenAI

from src.chat.domain.agent_client import AgentClient
from src.shared.chat_request_logger import log_chat_event, log_chat_exception
from src.tools.application.formatters.openai_formatter import OpenAiFormatter
from src.shared.environment import config


class OpenAiClient(AgentClient):
    def __init__(self):
        self.__client = OpenAI(
            api_key=config.get("OPENROUTER_API_KEY"),
            base_url="https://openrouter.ai/api/v1",
        )
        self.__tools = OpenAiFormatter.format()
        self.__model = 'z-ai/glm-4.5-air:free'
    
    def complete(self, message: list[dict]) -> dict:
        log_chat_event(
            "openai_client_completion_started",
            model=self.__model,
            message_count=len(message),
            tool_count=len(self.__tools),
            message=message,
        )
        try:
            response = self.__client.chat.completions.create(
                model=self.__model,
                messages=message,
                tools=self.__tools,
                tool_choice="auto",
                extra_body={"reasoning": {"enabled": True}}
            )
            choice = response.choices[0]
            msg = choice.message

            tool_calls = []
            if choice.finish_reason == "tool_calls" and msg.tool_calls:
                for tc in msg.tool_calls:
                    args = json.loads(tc.function.arguments or "{}") or {}
                    tool_calls.append({
                        "id": tc.id,
                        "name": tc.function.name,
                        "arguments": args,
                    })

            log_chat_event(
                "openai_client_completion_succeeded",
                model=self.__model,
                finish_reason=choice.finish_reason,
                tool_call_count=len(tool_calls),
                text_length=len(msg.content or ""),
            )
            return {
                "finish_reason": choice.finish_reason,
                "message": msg,
                "tool_calls": tool_calls,
                "text": msg.content or "",
            }
        except Exception:
            log_chat_exception(
                "openai_client_completion_failed",
                model=self.__model,
                message_count=len(message),
            )
            raise
