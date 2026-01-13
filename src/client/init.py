from openai import AsyncOpenAI, RateLimitError, APIConnectionError, APIError
from typing import Any, AsyncGenerator
from dataclasses import dataclass
from client.response.event_type import EventType
from client.response.response import TextDelta, TokenUsage,StreamEvent
import asyncio

@dataclass
class RequestArgs:
    model:str
    messsage:list
    stream:bool

class LLMClient:
    # function to initialize the LLM Client
    def __init__(self) -> None: # init function returns nothing for now 
        self._client : AsyncOpenAI | None = None
        self._max_retries:int = 5

    # Function to get / create client
    def get_client(self) -> AsyncOpenAI: # get client retutns AsuncOpenAI isntance for now 
        if self._client is None:
            self._client = AsyncOpenAI(
                api_key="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",
                base_url="https://openrouter.ai/api/v1",
            )
        return self._client
    
    #function to cloes the client
    async def close(self) -> None:
        if self._client:
            await self._client.close()
            self._client = None
    
    # function for chat
    async def chat_completion(
            self,
            messages:list[dict[str,Any]], # list for previous messages, dict for two states that is role and message
            stream:bool = True # if response should be streaming response or not , default true
            ) -> AsyncGenerator[StreamEvent,None]:
        client  = self.get_client()
        reqargs:RequestArgs = {
            "model":"mistralai/devstral-2512:free",
            "messages":messages,
            "stream":stream
        }
        for attempt in range(self._max_retries+1):
            try:
                if stream:
                    async for event in  self._stream_response(client,reqargs):
                        yield event
                    return
                else:
                    event = await self._non_stream_response(client,reqargs)
                    yield event
                return
            except RateLimitError as err:
                if attempt < self._max_retries:
                    wait_time = 2**attempt
                    await asyncio.sleep(wait_time)
                else:
                    yield StreamEvent(
                        type=EventType.ERROR,
                        error= f'Rate limit exceeded: {err}',
                    )
                    return
            except APIConnectionError as err:
                if attempt < self._max_retries:
                    wait_time = 2**attempt
                    await asyncio.sleep(wait_time)
                else:
                    yield StreamEvent(
                        type=EventType.ERROR,
                        error= f'Connection Error: {err}',
                    )
                    return
            except APIError as err:
                yield StreamEvent(
                    type=EventType.ERROR,
                    error= f'API Error: {err}',
                )
                return
            except Exception as err:
                yield StreamEvent(
                    type=EventType.ERROR,
                    error=f'Unkown Error : {err}',
                )
                return

    # function for stream response 
    async def _stream_response(
        self,
        client:AsyncOpenAI,
        reqargs: dict[str,Any] # request Arguments like model and list of message , stream option etc
        ) -> AsyncGenerator[StreamEvent,None]:
        response = await client.chat.completions.create(**reqargs)
        usage:TokenUsage | None = None
        finish_reason:str | None = None
        async for chunk in response:
            if hasattr(chunk, "usage") and chunk.usage:
                usage = TokenUsage(
                prompt_tokens=chunk.usage.prompt_tokens,
                completion_tokens=chunk.usage.completion_tokens,
                total_tokens= chunk.usage.total_tokens,
                cached_tokens=chunk.usage.prompt_tokens_details.cached_tokens,
                )
            if not chunk.choices:
                continue

            choice  = chunk.choices[0]
            delta = choice.delta

            if choice.finish_reason:
                finish_reason=choice.finish_reason
            
            if delta.content:
                yield StreamEvent(
                    type=EventType,
                    text_delta = TextDelta(delta.content),
                )
        
        yield StreamEvent(
            type=EventType.MESSAGE_COMPLETE,
            finish_reason=finish_reason,
            usage=usage,
        )

    # funtion for non stream response 
    async def _non_stream_response(
        self,
        client:AsyncOpenAI,
        reqargs: dict[str,Any] # request Arguments like model and list of message , stream option etc
        ) -> StreamEvent:
        response = await client.chat.completions.create(**reqargs) # de construct objects and pass every thing together
        choice = response.choices[0]
        message = choice.message
        text_delta = None
        usage = None
        if message.content:
            text_delta = TextDelta(content=message.content)

        if response.usage:
            usage = TokenUsage(
                prompt_tokens=response.usage.prompt_tokens,
                completion_tokens=response.usage.completion_tokens,
                total_tokens= response.usage.total_tokens,
                cached_tokens=response.usage.prompt_tokens_details.cached_tokens,
            )
        return StreamEvent(
            type=EventType.MESSAGE_COMPLETE,
            text_delta=text_delta,
            finish_reason=choice.finish_reason,
            usage=usage
        )
             