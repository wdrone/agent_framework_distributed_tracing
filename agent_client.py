import asyncio
import os

from dotenv import load_dotenv
import httpx
from azure.identity import AzureCliCredential
from agent_framework import ChatAgent, MCPStreamableHTTPTool, setup_logging
from agent_framework.observability import configure_otel_providers
from opentelemetry import trace, propagate
from agent_framework.azure import AzureOpenAIChatClient
from opentelemetry.instrumentation.httpx import HTTPXClientInstrumentor

load_dotenv()
configure_otel_providers()
setup_logging()
HTTPXClientInstrumentor().instrument()

MCP_URL = os.getenv("MCP_URL", "http://127.0.0.1:8000/mcp")
AZURE_AI_FOUNDRY_ENDPOINT = os.getenv("AZURE_AI_FOUNDRY_ENDPOINT")
AZURE_AI_FOUNDRY_MODEL = os.getenv("AZURE_AI_FOUNDRY_MODEL")
AZURE_AI_FOUNDRY_API_VERSION = os.getenv("AZURE_AI_FOUNDRY_API_VERSION", "2024-12-01-preview")


async def main() -> None:
    tracer = trace.get_tracer(__name__)
    with tracer.start_as_current_span("test.mcp_distributed_tracing"):
        async def inject_traceparent(request: httpx.Request) -> None:
            propagate.inject(request.headers)

        async with (
            httpx.AsyncClient(event_hooks={"request": [inject_traceparent]}) as http_client,
            MCPStreamableHTTPTool(
                name="mcp-localhost",
                url=MCP_URL,
                headers={},
                http_client=http_client,
            ) as mcp_server,
            ChatAgent(
                chat_client=AzureOpenAIChatClient(
                    endpoint=AZURE_AI_FOUNDRY_ENDPOINT,
                    deployment_name=AZURE_AI_FOUNDRY_MODEL,
                    api_version=AZURE_AI_FOUNDRY_API_VERSION,
                    credential=AzureCliCredential(),
                ),
                name="PingAgent",
                instructions="Use the MCP tool to call ping and return the echoed message.",
            ) as agent,
        ):
            result = await agent.run(
                "Call the ping tool with message 'otel test' and return only the echoed value.",
                tools=mcp_server,
            )
            print(result)


if __name__ == "__main__":
    asyncio.run(main())
