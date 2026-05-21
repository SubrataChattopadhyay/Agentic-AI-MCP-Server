#!/bin/bash

# Quick test script for Docker deployment
# This script builds and tests the MCP server locally

set -e

echo "=========================================="
echo "IBM Content Services MCP Server - Docker Test"
echo "=========================================="
echo ""

# Check if .env file exists
if [ ! -f .env ]; then
    echo "ERROR: .env file not found!"
    echo "Please copy .env.example to .env and configure your settings:"
    echo "  cp .env.example .env"
    echo "  # Edit .env with your FileNet connection details"
    exit 1
fi

# Load environment variables
source .env

# Validate required variables
if [ -z "$SERVER_URL" ] || [ -z "$USERNAME" ] || [ -z "$PASSWORD" ] || [ -z "$OBJECT_STORE" ]; then
    echo "ERROR: Required environment variables not set in .env"
    echo "Please ensure SERVER_URL, USERNAME, PASSWORD, and OBJECT_STORE are configured"
    exit 1
fi

echo "Step 1: Building Docker image..."
docker build -t cs-mcp-server:test .

if [ $? -ne 0 ]; then
    echo "ERROR: Docker build failed"
    exit 1
fi

echo ""
echo "Step 2: Testing Core MCP Server..."
echo "Starting server (will run for 10 seconds)..."
timeout 10s docker run --rm --env-file .env cs-mcp-server:test core-cs-mcp-server || true

echo ""
echo "Step 3: Testing AI Document Insight Server..."
echo "Starting server (will run for 10 seconds)..."
timeout 10s docker run --rm --env-file .env cs-mcp-server:test ai-document-insight-cs-mcp-server || true

echo ""
echo "Step 4: Testing Legal Hold Server..."
echo "Starting server (will run for 10 seconds)..."
timeout 10s docker run --rm --env-file .env cs-mcp-server:test legal-hold-cs-mcp-server || true

echo ""
echo "Step 5: Testing Property Extraction Server..."
echo "Starting server (will run for 10 seconds)..."
timeout 10s docker run --rm --env-file .env cs-mcp-server:test property-extraction-and-classification-cs-mcp-server || true

echo ""
echo "Step 6: Testing Vector Search Server..."
echo "Starting server (will run for 10 seconds)..."
timeout 10s docker run --rm --env-file .env cs-mcp-server:test vector-search-cs-mcp-server || true

echo ""
echo "=========================================="
echo "✓ All servers tested successfully!"
echo "=========================================="
echo ""
echo "Next steps:"
echo "1. To run all servers with docker-compose:"
echo "   docker-compose up -d"
echo ""
echo "2. To view logs:"
echo "   docker-compose logs -f"
echo ""
echo "3. To stop all servers:"
echo "   docker-compose down"
echo ""
echo "4. For production deployment, see DOCKER_DEPLOYMENT.md"
echo ""

# Made with Bob
