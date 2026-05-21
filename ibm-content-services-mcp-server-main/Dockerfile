# Multi-stage build for IBM Content Services MCP Server
# This Dockerfile creates a production-ready image with all 5 MCP servers

FROM python:3.13-slim AS builder

# Install system dependencies
RUN apt-get update && apt-get install -y \
    git \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Install uv package manager
RUN curl -LsSf https://astral.sh/uv/install.sh | sh
ENV PATH="/root/.local/bin:/root/.cargo/bin:${PATH}"

# Set working directory
WORKDIR /app

# Copy project files
COPY pyproject.toml uv.lock ./
COPY src/ ./src/
COPY README.md LICENSE ./
COPY mcp_http_server.py mcp_http_sse_server.py ./

# Install dependencies and build the package
RUN /root/.local/bin/uv pip install --system -e .

# Production stage
FROM python:3.13-slim AS production

# Install runtime dependencies
RUN apt-get update && apt-get install -y \
    ca-certificates \
    && rm -rf /var/lib/apt/lists/*

# Copy and install custom certificates (SIT and DEV)
COPY ibmejsdemo21.us-south.containers.appdomain.cloud.crt /usr/local/share/ca-certificates/ibmejsdemo21-sit.crt
COPY ibmejsentdemo.us-south.containers.appdomain.cloud-Dev.crt /usr/local/share/ca-certificates/ibmejsentdemo-dev.crt
RUN update-ca-certificates

# Create non-root user
RUN useradd -m -u 1000 mcp && \
    mkdir -p /app && \
    chown -R mcp:mcp /app

WORKDIR /app

# Copy installed packages from builder
COPY --from=builder /usr/local/lib/python3.13/site-packages /usr/local/lib/python3.13/site-packages
COPY --from=builder /usr/local/bin /usr/local/bin
COPY --from=builder /app /app

# Switch to non-root user
USER mcp

# Environment variables (can be overridden at runtime)
# Note: TOKEN_REFRESH is not sensitive - it's just a refresh interval in seconds
ENV PYTHONUNBUFFERED=1 \
    LOG_LEVEL=INFO \
    REQUEST_TIMEOUT=30.0 \
    POOL_CONNECTIONS=100 \
    POOL_MAXSIZE=100

# Expose port for health checks (if needed)
EXPOSE 8080

# Default command runs the core server
# Override with docker run command to run different servers
CMD ["core-cs-mcp-server"]

# Made with Bob
