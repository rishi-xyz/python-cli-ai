import asyncio
import sys
import click

from agent.agent import Agent
from agent.event import AgentEventType
from ui.terminal_ui import TUI,get_console

console = get_console()

class CommandLineInterface:
    def __init__(self):
        self.agent : Agent | None = None
        self.tui = TUI(console)

    async def run_single(self,message) -> str |None:
        async with Agent() as agent:
            self.agent = agent
            return await self._process_message(message)

    async def _process_message(self,message:str) ->str | None:
        if not self.agent:
            return None
        
        assitant_streaming = False
        final_response : str | None = None

        async for event in self.agent.run(message):
            if event.type == AgentEventType.TEXT_DELTA:
                content = event.data.get("content","")
                if not assitant_streaming:
                    self.tui.begin_assistant()
                    assitant_streaming = True
                self.tui.stream_assistant_delta(content)
            elif event.type == AgentEventType.TEXT_COMPLETE:
                final_response = event.data.get("content")
                if assitant_streaming:
                    self.tui.end_assistant()
                    assitant_streaming = False
            
            elif event.type == AgentEventType.AGENT_ERROR:
                error = event.data.get("error","Unknown error")
                console.print(f"\n[error]Error:{error}[/error]") 
        return final_response

@click.command() # entire function is a command executable
@click.argument("prompt", required=True)
def main(
    prompt: str | None,
):
    cli = CommandLineInterface()
    # messages = [{
    #     "role":"user",
    #     "content":prompt
    # }]
    if prompt:
        result = asyncio.run(cli.run_single(prompt))
        if result is None:
            sys.exit(1) 

main()