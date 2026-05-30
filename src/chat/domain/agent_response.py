from dataclasses import dataclass


@dataclass
class AgentResponse:
    text: str
    success: bool = True
    error_message: str | None = None

    @classmethod
    def error(cls, message: str) -> "AgentResponse":
        return cls(text="Ocorreu um erro ao processar a solicitação.", success=False, error_message=message)
    
    @classmethod
    def success(cls, text: str) -> "AgentResponse":
        return cls(text=text, success=True)