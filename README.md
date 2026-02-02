# repro_af_distrbuted_tracing
Reproduce agent framework distributed tracing error

## Minimal MCP server with OpenTelemetry

This repo includes a minimal MCP server that exports traces and logs to an OTLP/HTTP collector (e.g., AI Toolkit tracing collector).

### Setup

1. Create a virtual environment.
2. Install dependencies:

```
pip install -r .\requirements.txt
```

3. Configure environment variables in [.env](.env) (see [.env.example](.env.example)).
4. Start your OTLP collector (VSCode AI Toolit Extension default endpoint: http://localhost:4318).
5. Run the MCP server.

> Note: AI Toolkit uses OTLP/HTTP. Ensure `OTEL_EXPORTER_OTLP_PROTOCOL=http/protobuf` is set.

### Run

Env vars are loaded from [.env](.env):

Then run:

```
python mcp_server.py
```

The server listens on http://127.0.0.1:8000 (configurable via .env) and exposes a single tool named `ping` that emits a log and a span.

## Minimal Agent Framework client

This repo also includes a minimal Agent Framework client that calls the MCP `ping` tool via HTTP.

### Setup

1. Install dependencies:

```
pip install -r .\requirements.txt
```

2. Configure .env:

- `MCP_URL` (default: `http://127.0.0.1:8000/mcp`)
- `AZURE_AI_FOUNDRY_ENDPOINT` (required)
- `AZURE_AI_FOUNDRY_MODEL` (required)
- `AZURE_AI_FOUNDRY_API_VERSION` (default: `2024-12-01-preview`)

### Run

Start the MCP server first, then run:

```
python agent_client.py
```

The client uses Agent Framework's `MCPStreamableHTTPTool` and a `ChatAgent` with `AzureOpenAIChatClient` (Azure CLI OAuth) to call the `ping` tool.
