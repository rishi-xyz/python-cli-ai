from client.init import LLMClient
import asyncio

async def main():
    client = LLMClient()
    messages = [{
        "role":"user",
        "content":"Hello"
    }]
    async for event in client.chat_completion(messages,stream=True):
        print(event) 
    print("done")

asyncio.run(main())