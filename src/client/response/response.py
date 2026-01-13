from __future__ import annotations
from dataclasses import dataclass
from client.response.event_type import EventType

@dataclass
class TextDelta:
    content: str
    
    def __str__(self):
        return self.content


@dataclass
class TokenUsage:
    prompt_tokens:int = 0
    completion_tokens:int = 0
    total_tokens:int = 0
    cached_tokens:int = 0

    def __add__(self,others:TokenUsage): #needs from __future__ import annotations
        return TokenUsage(
            prompt_tokens=self.prompt_tokens + others.prompt_tokens,
            completion_tokens= self.completion_tokens + others.completion_tokens,
            total_tokens= self.total_tokens + others.total_tokens,
            cached_tokens= self.cached_tokens + others.cached_tokens
        )
        

@dataclass
class StreamEvent:
    type: EventType
    text_delta:TextDelta | None = None
    error: str | None = None
    finish_reason : str | None = None
    usage: TokenUsage | None = None