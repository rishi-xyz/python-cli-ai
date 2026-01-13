from client.init import LLMClient
import asyncio
import click
from typing import Any

async def runAgent(messages:dict[str,Any]):
    client = LLMClient()
    async for event in client.chat_completion(messages,stream=True):
        print(event)
    return

@click.command() # entire function is a command executable
@click.argument("prompt", required=False)
def main(
    prompt: str | None,
):
    print(prompt)
    messages = [{
        "role":"user",
        "content":prompt
    }]
    asyncio.run(runAgent(messages)) 
    print("done")
    return

main()