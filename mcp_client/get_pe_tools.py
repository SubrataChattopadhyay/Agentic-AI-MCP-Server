from mcp_client import MCPHTTPClient
import json
import os

client = MCPHTTPClient('http://localhost:8000')
tools = client.list_tools('property-extraction')
print(f'Found {len(tools)} tools')

# Save to parent directory
output_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'property_extraction_tools_http.json')

data = {
    'server': 'property-extraction',
    'connection': 'http',
    'url': 'http://localhost:8000',
    'tool_count': len(tools),
    'tools': tools
}

with open(output_path, 'w') as f:
    json.dump(data, f, indent=2)

print(f'Saved to {output_path}')
print('\nTools:')
for i, t in enumerate(tools, 1):
    print(f"{i}. {t['name']}")
    print(f"   Description: {t['description'][:100]}...")

# Made with Bob
