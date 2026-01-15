from dataclasses import dataclass
from enum import Enum

@dataclass
class StreamEventType(str,Enum):
    #text delta is the text gave by llm till that point in time
    TEXT_DELTA = "text_delta"
    MESSAGE_COMPLETE = "message_complete"
    ERROR = "error" 
