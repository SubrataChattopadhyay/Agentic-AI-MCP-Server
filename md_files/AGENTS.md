# AGENTS.md

This file provides guidance to agents when working with code in this repository.

## Project Structure

- **Multiple MCP Server Entry Points**: Project has 5 distinct server entry points in [`pyproject.toml`](ibm-content-services-mcp-server-main/pyproject.toml:26-31) (core, vector-search, ai-document-insight, legal-hold, property-extraction-and-classification)
- **Server-Specific Tool Registration**: Each server type registers different tool subsets via [`mcp_server_main.py`](ibm-content-services-mcp-server-main/src/cs_mcp_server/mcp_server_main.py) - tools are NOT universally available
- **Nested Project Structure**: Actual source code is in `ibm-content-services-mcp-server-main/` subdirectory, NOT project root

## Build & Run Commands

```bash
# Install with uv (required - uses uv_build backend)
uvx --from ./ibm-content-services-mcp-server-main <server-name>

# Server names: core-cs-mcp-server, vector-search-cs-mcp-server, 
# ai-document-insight-cs-mcp-server, legal-hold-cs-mcp-server,
# property-extraction-and-classification-cs-mcp-server
```

## Critical Non-Obvious Patterns

### Import Convention
- **MUST use absolute imports**: `from cs_mcp_server.module import X` (NOT relative imports like `from .module import X`)
- Pattern enforced throughout codebase in [`mcp_server_main.py`](ibm-content-services-mcp-server-main/src/cs_mcp_server/mcp_server_main.py:32-51)

### Constants Usage
- **ALL magic numbers/strings centralized**: [`constants.py`](ibm-content-services-mcp-server-main/src/cs_mcp_server/utils/constants.py) contains 347 lines of constants
- **Scoring thresholds are tuned values**: Don't modify scoring constants without understanding fuzzy matching algorithm
- **Resource prefix validation**: Server-specific prefixes (DI_, LH_, CL_, PE_) are NOT arbitrary - they're validation requirements

### Tool Registration Pattern
- Tools registered via `register_*_tools(mcp, graphql_client, metadata_cache)` functions
- **Global `mcp` instance**: Initialized once per server type in [`_initialize_mcp_server()`](ibm-content-services-mcp-server-main/src/cs_mcp_server/mcp_server_main.py:80-97)
- Each tool function decorated with `@mcp.tool(name="tool_name")`

### GraphQL Client Wrapper
- **Custom async wrapper**: [`graphql_client_execute_async_wrapper`](ibm-content-services-mcp-server-main/src/cs_mcp_server/client/graphql_client.py) handles retries and error formatting
- **Three auth methods**: Basic, OAuth, and Zen/IAM (Cloud Pak specific) - NOT standard OAuth flow

### Metadata Caching
- **MetadataCache is stateful**: Caches class definitions per root class type (Document, Folder, Annotation, CustomObject)
- Cache initialized with known root classes in [`metadata.py`](ibm-content-services-mcp-server-main/src/cs_mcp_server/cache/metadata.py:45-52)

### Property Filtering
- **Hidden filtering logic**: [`get_class_specific_property_names()`](ibm-content-services-mcp-server-main/src/cs_mcp_server/utils/utils.py:31-89) filters out system properties, hidden properties, ENUM cardinality, OBJECT/BINARY types
- **EXCLUDED_PROPERTY_NAMES**: GenaiDateIndexed and GenaiWatsonxSummary are hardcoded exclusions

## Environment Variables

- **SSL_ENABLED accepts 3 types**: `true` (system certs), `false` (disable), or path to cert file
- **TOKEN_REFRESH**: Default 1800 seconds (30 min) - token refresh interval
- **RESOURCES_FOLDER**: Server-specific defaults (e.g., `/resources/AIDocumentInsight` for AI server)
- **RESOURCES_PREFIX_VALIDATION**: `strict`/`warn`/`off` - controls prefix enforcement

## Version Requirements

- **Python 3.13+ required**: Specified in [`.python-version`](ibm-content-services-mcp-server-main/.python-version:1)
- **uv_build backend**: Uses `uv_build>=0.8.2,<0.9.0` (NOT standard setuptools)