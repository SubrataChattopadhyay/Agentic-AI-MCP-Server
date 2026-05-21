"""
Document Property Viewer - Flask Backend
Connects to MCP HTTP Server to retrieve document properties
"""

from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import requests
import os
from dotenv import load_dotenv
import logging

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
CORS(app)

# Configuration
MCP_HTTP_URL = os.getenv('MCP_HTTP_URL', 'http://localhost:8000')
FLASK_HOST = os.getenv('FLASK_HOST', '0.0.0.0')
FLASK_PORT = int(os.getenv('FLASK_PORT', 5000))
FLASK_DEBUG = os.getenv('FLASK_DEBUG', 'True').lower() == 'true'


class MCPClient:
    """Client for interacting with MCP HTTP Server"""
    
    def __init__(self, base_url):
        self.base_url = base_url.rstrip('/')
        self.session = requests.Session()
    
    def health_check(self):
        """Check if MCP server is healthy"""
        try:
            response = self.session.get(f"{self.base_url}/health", timeout=5)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            logger.error(f"Health check failed: {e}")
            return None
    
    def list_tools(self, server_name):
        """List all tools for a server"""
        try:
            response = self.session.get(
                f"{self.base_url}/servers/{server_name}/tools",
                timeout=10
            )
            response.raise_for_status()
            return response.json()['tools']
        except Exception as e:
            logger.error(f"Failed to list tools for {server_name}: {e}")
            return []
    
    def call_tool(self, server_name, tool_name, arguments):
        """Execute a tool on MCP server"""
        try:
            payload = {
                "tool_name": tool_name,
                "arguments": arguments
            }
            response = self.session.post(
                f"{self.base_url}/servers/{server_name}/tools/{tool_name}",
                json=payload,
                timeout=30
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            logger.error(f"Failed to call tool {tool_name}: {e}")
            raise


# Initialize MCP client
mcp_client = MCPClient(MCP_HTTP_URL)


@app.route('/')
def index():
    """Render main UI page"""
    return render_template('index.html')


@app.route('/api/health', methods=['GET'])
def health():
    """Check health of MCP server"""
    health_status = mcp_client.health_check()
    if health_status:
        return jsonify({
            'success': True,
            'mcp_server': health_status
        })
    else:
        return jsonify({
            'success': False,
            'error': 'MCP server is not responding'
        }), 503


@app.route('/api/get-properties', methods=['POST'])
def get_properties():
    """
    Get document properties using MCP tools
    
    Request body:
    {
        "identifier": "document-guid-or-path",
        "use_property_extraction": true/false (optional, default: true)
    }
    """
    try:
        data = request.get_json()
        identifier = data.get('identifier')
        use_property_extraction = data.get('use_property_extraction', True)
        
        if not identifier:
            return jsonify({
                'success': False,
                'error': 'Document identifier is required'
            }), 400
        
        logger.info(f"Getting properties for document: {identifier}")
        
        result = {
            'identifier': identifier,
            'properties': None,
            'text_extract': None,
            'class_properties': None,
            'tool_used': None
        }
        
        # Try property extraction first (if enabled)
        if use_property_extraction:
            try:
                logger.info("Attempting property extraction...")
                pe_result = mcp_client.call_tool(
                    'property-extraction',
                    'property_extraction',
                    {'identifier': identifier}
                )
                
                if pe_result.get('content'):
                    content = pe_result['content'][0]
                    if content.get('type') == 'text':
                        import json
                        data = json.loads(content['text'])
                        result['text_extract'] = data.get('text_extract')
                        result['class_properties'] = data.get('properties', [])
                        result['tool_used'] = 'property_extraction'
                        logger.info("Property extraction successful")
            except Exception as e:
                logger.warning(f"Property extraction failed: {e}")
        
        # Get basic document properties from core server
        try:
            logger.info("Getting document properties from core server...")
            doc_props = mcp_client.call_tool(
                'core',
                'get_document_properties',
                {'identifier': identifier}
            )
            
            if doc_props.get('result'):
                # Handle the new response format with 'result' array
                result_content = doc_props['result'][0]
                if result_content.get('type') == 'text':
                    import json
                    props_data = json.loads(result_content['text'])
                    result['properties'] = props_data
                    if not result['tool_used']:
                        result['tool_used'] = 'get_document_properties'
                    logger.info("Document properties retrieved successfully")
            elif doc_props.get('content'):
                # Handle old response format with 'content' array
                content = doc_props['content'][0]
                if content.get('type') == 'text':
                    import json
                    props_data = json.loads(content['text'])
                    result['properties'] = props_data
                    if not result['tool_used']:
                        result['tool_used'] = 'get_document_properties'
                    logger.info("Document properties retrieved successfully")
        except Exception as e:
            logger.error(f"Failed to get document properties: {e}")
            if not result['tool_used']:
                return jsonify({
                    'success': False,
                    'error': f'Failed to retrieve document properties: {str(e)}'
                }), 500
        
        return jsonify({
            'success': True,
            'data': result
        })
        
    except Exception as e:
        logger.error(f"Error in get_properties: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/list-classes', methods=['POST'])
def list_classes():
    """
    List all classes for a root class type
    
    Request body:
    {
        "root_class": "Document" | "Folder" | "Annotation" | "CustomObject"
    }
    """
    try:
        data = request.get_json()
        root_class = data.get('root_class', 'Document')
        
        logger.info(f"Listing classes for root class: {root_class}")
        
        result = mcp_client.call_tool(
            'property-extraction',
            'list_all_classes',
            {'root_class': root_class}
        )
        
        if result.get('content'):
            content = result['content'][0]
            if content.get('type') == 'text':
                import json
                classes = json.loads(content['text'])
                return jsonify({
                    'success': True,
                    'data': classes
                })
        
        return jsonify({
            'success': False,
            'error': 'Failed to retrieve classes'
        }), 500
        
    except Exception as e:
        logger.error(f"Error in list_classes: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


if __name__ == '__main__':
    logger.info(f"Starting Document Property Viewer on {FLASK_HOST}:{FLASK_PORT}")
    logger.info(f"MCP Server URL: {MCP_HTTP_URL}")
    
    # Check MCP server health on startup
    health_status = mcp_client.health_check()
    if health_status:
        logger.info(f"✅ MCP Server is healthy: {health_status}")
    else:
        logger.warning("⚠️ MCP Server is not responding")
    
    app.run(host=FLASK_HOST, port=FLASK_PORT, debug=FLASK_DEBUG)

# Made with Bob
