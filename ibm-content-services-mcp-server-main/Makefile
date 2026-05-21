.PHONY: help build test run-core run-ai run-legal run-property run-vector up down logs clean

# Default target
help:
	@echo "IBM Content Services MCP Server - Docker Commands"
	@echo ""
	@echo "Available targets:"
	@echo "  make build          - Build Docker image"
	@echo "  make test           - Run quick tests on all servers"
	@echo "  make run-core       - Run Core MCP Server"
	@echo "  make run-ai         - Run AI Document Insight Server"
	@echo "  make run-legal      - Run Legal Hold Server"
	@echo "  make run-property   - Run Property Extraction Server"
	@echo "  make run-vector     - Run Vector Search Server"
	@echo "  make up             - Start all servers with docker-compose"
	@echo "  make down           - Stop all servers"
	@echo "  make logs           - View logs from all servers"
	@echo "  make clean          - Remove Docker images and containers"
	@echo ""
	@echo "Prerequisites:"
	@echo "  - Copy .env.example to .env and configure your settings"
	@echo "  - Ensure Docker and Docker Compose are installed"

# Build Docker image
build:
	@echo "Building Docker image..."
	docker build -t cs-mcp-server:latest .

# Test all servers
test: build
	@echo "Testing all MCP servers..."
	@./test-docker-local.sh || ./test-docker-local.bat

# Run individual servers
run-core: build
	@echo "Running Core MCP Server..."
	docker run --rm --env-file .env cs-mcp-server:latest core-cs-mcp-server

run-ai: build
	@echo "Running AI Document Insight Server..."
	docker run --rm --env-file .env cs-mcp-server:latest ai-document-insight-cs-mcp-server

run-legal: build
	@echo "Running Legal Hold Server..."
	docker run --rm --env-file .env cs-mcp-server:latest legal-hold-cs-mcp-server

run-property: build
	@echo "Running Property Extraction Server..."
	docker run --rm --env-file .env cs-mcp-server:latest property-extraction-and-classification-cs-mcp-server

run-vector: build
	@echo "Running Vector Search Server..."
	docker run --rm --env-file .env cs-mcp-server:latest vector-search-cs-mcp-server

# Docker Compose commands
up: build
	@echo "Starting all servers with docker-compose..."
	docker-compose up -d
	@echo "Servers started. Use 'make logs' to view logs."

down:
	@echo "Stopping all servers..."
	docker-compose down

logs:
	@echo "Viewing logs (Ctrl+C to exit)..."
	docker-compose logs -f

# Cleanup
clean:
	@echo "Cleaning up Docker resources..."
	docker-compose down -v
	docker rmi cs-mcp-server:latest cs-mcp-server:test || true
	@echo "Cleanup complete."

# Check environment
check-env:
	@if [ ! -f .env ]; then \
		echo "ERROR: .env file not found!"; \
		echo "Please copy .env.example to .env and configure your settings:"; \
		echo "  cp .env.example .env"; \
		exit 1; \
	fi
	@echo "Environment file found."

# Made with Bob
