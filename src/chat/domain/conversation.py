from dataclasses import dataclass, field


@dataclass
class Message:
    role: str
    content: str

@dataclass
class Conversation:
    _messages: list[Message] = field(default_factory=list)

    @property
    def messages(self) -> list[Message]:
        return self._messages
    
    def add_user_message(self, content: str) -> None:
        self._messages.append(Message(role="user", content=content))
    
    def add_assistant_message(self, content: str) -> None:
        self._messages.append(Message(role="assistant", content=content))

    def to_dict_list(self) -> list[dict]:
        return [{"role": m.role, "content": m.content} for m in self._messages]
    
    @classmethod
    def from_dict_list(cls, dict_list: list[dict]) -> "Conversation":
        conv = cls()
        for m in dict_list:
            conv._messages.append(Message(role=m["role"], content=m["content"]))
        return conv