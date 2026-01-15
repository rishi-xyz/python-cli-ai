from __future__ import annotations
from dataclasses import dataclass
from client.response.event_type import StreamEventType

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
    type: StreamEventType
    text_delta:TextDelta | None = None
    error: str | None = None
    finish_reason : str | None = None
    usage: TokenUsage | None = None

    @classmethod
    def stream_error(self,error_text,err):
        return cls(
            type = StreamEventType.ERROR,
            error = f'{error_text} : {err}',
        )