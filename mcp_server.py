import logging
import os
from typing import Any

from mcp.server.fastmcp import FastMCP, Context
from dotenv import load_dotenv
from opentelemetry import trace, propagate
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor

load_dotenv()

OTLP_ENDPOINT = os.getenv("OTEL_EXPORTER_OTLP_ENDPOINT", "http://localhost:4318")
OTLP_TRACES_ENDPOINT = os.getenv("OTEL_EXPORTER_OTLP_TRACES_ENDPOINT")
MCP_HOST = os.getenv("MCP_HOST", "127.0.0.1")
MCP_PORT = int(os.getenv("MCP_PORT", "8000"))


def configure_otel() -> None:
    resource = Resource.create({"service.name": "mcp-simple-server"})

    tracer_provider = TracerProvider(resource=resource)
    trace.set_tracer_provider(tracer_provider)

    span_exporter = OTLPSpanExporter(
        endpoint=OTLP_TRACES_ENDPOINT or OTLP_ENDPOINT
    )
    tracer_provider.add_span_processor(BatchSpanProcessor(span_exporter))


configure_otel()
logger = logging.getLogger(__name__)

mcp = FastMCP("minimal-otel-mcp", host=MCP_HOST, port=MCP_PORT)


@mcp.tool()
async def ping(message: str = "hello", ctx: Context | None = None) -> dict[str, Any]:
    """Return a response and emit a log and span."""
    tracer = trace.get_tracer(__name__)
    logger.info("ping called", extra={"app.message": message})

    headers: dict[str, str] = {}
    if ctx is not None:
        request = ctx.request_context.request
        if request is not None and hasattr(request, "headers"):
            headers = dict(request.headers)

    parent_context = propagate.extract(headers)
    with tracer.start_as_current_span("mcp.tool.ping", context=parent_context) as span:
        span.set_attribute("app.message", message)
        return {"ok": True, "echo": message}


if __name__ == "__main__":
    mcp.run(transport="streamable-http")
