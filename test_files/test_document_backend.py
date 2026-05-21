"""
Direct backend test for document GUID {70EA259E-0000-CF13-9D28-8DF998189BB9}
Tests MCP servers directly without HTTP layer
"""

import asyncio
import json
import logging
from pathlib import Path
import sys

# Add mcp_client to path
sys.path.insert(0, str(Path(__file__).parent / "mcp_client"))

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Document GUID to test
DOCUMENT_GUID = "{70EA259E-0000-CF13-9D28-8DF998189BB9}"


async def test_core_server():
    """Test core server get_document_properties tool"""
    logger.info("=" * 80)
    logger.info("Testing CORE SERVER")
    logger.info("=" * 80)
    
    server_params = StdioServerParameters(
        command="uvx",
        args=[
            "--from",
            "./ibm-content-services-mcp-server-main",
            "core-cs-mcp-server"
        ],
        env=None
    )
    
    try:
        async with stdio_client(server_params) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                
                # List available tools
                tools_result = await session.list_tools()
                logger.info(f"Available tools: {[tool.name for tool in tools_result.tools]}")
                
                # Call get_document_properties
                logger.info(f"\nCalling get_document_properties for: {DOCUMENT_GUID}")
                result = await session.call_tool(
                    "get_document_properties",
                    arguments={"identifier": DOCUMENT_GUID}
                )
                
                logger.info("\n" + "=" * 80)
                logger.info("CORE SERVER RESULT:")
                logger.info("=" * 80)
                
                if result.content:
                    for content in result.content:
                        if hasattr(content, 'text'):
                            try:
                                data = json.loads(content.text)
                                logger.info(json.dumps(data, indent=2))
                            except:
                                logger.info(content.text)
                
                return result
                
    except Exception as e:
        logger.error(f"Core server test failed: {e}", exc_info=True)
        return None


async def test_property_extraction_server():
    """Test property extraction server"""
    logger.info("\n" + "=" * 80)
    logger.info("Testing PROPERTY EXTRACTION SERVER")
    logger.info("=" * 80)
    
    server_params = StdioServerParameters(
        command="uvx",
        args=[
            "--from",
            "./ibm-content-services-mcp-server-main",
            "property-extraction-and-classification-cs-mcp-server"
        ],
        env=None
    )
    
    try:
        async with stdio_client(server_params) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                
                # List available tools
                tools_result = await session.list_tools()
                logger.info(f"Available tools: {[tool.name for tool in tools_result.tools]}")
                
                # Call property_extraction
                logger.info(f"\nCalling property_extraction for: {DOCUMENT_GUID}")
                result = await session.call_tool(
                    "property_extraction",
                    arguments={"identifier": DOCUMENT_GUID}
                )
                
                logger.info("\n" + "=" * 80)
                logger.info("PROPERTY EXTRACTION SERVER RESULT:")
                logger.info("=" * 80)
                
                if result.content:
                    for content in result.content:
                        if hasattr(content, 'text'):
                            try:
                                data = json.loads(content.text)
                                logger.info(json.dumps(data, indent=2))
                            except:
                                logger.info(content.text)
                
                return result
                
    except Exception as e:
        logger.error(f"Property extraction server test failed: {e}", exc_info=True)
        return None


async def main():
    """Run all tests"""
    logger.info(f"\n{'=' * 80}")
    logger.info(f"BACKEND TEST FOR DOCUMENT: {DOCUMENT_GUID}")
    logger.info(f"{'=' * 80}\n")
    
    # Test core server
    core_result = await test_core_server()
    
    # Test property extraction server
    pe_result = await test_property_extraction_server()
    
    # Summary
    logger.info("\n" + "=" * 80)
    logger.info("TEST SUMMARY")
    logger.info("=" * 80)
    logger.info(f"Core Server: {'✅ SUCCESS' if core_result else '❌ FAILED'}")
    logger.info(f"Property Extraction Server: {'✅ SUCCESS' if pe_result else '❌ FAILED'}")
    logger.info("=" * 80)


if __name__ == "__main__":
    asyncio.run(main())

# Made with Bob
