# Document Property Viewer

A web-based UI application that connects to IBM FileNet MCP servers to retrieve and display document properties.

## Features

- Simple web interface for entering document GUID or path
- Connects to MCP HTTP server
- Automatically selects the appropriate MCP tool
- Retrieves document properties from FileNet
- Displays properties in a user-friendly format

## Architecture

```
User Input (Document GUID/Path)
    ↓
Bob UI (HTML/JavaScript)
    ↓
Backend API (Python Flask)
    ↓
MCP HTTP Server
    ↓
Docker MCP Servers (Core/Property Extraction)
    ↓
FileNet Content Services
```

## Prerequisites

- Python 3.8+
- MCP HTTP Server running (docker-compose-http.yml)
- Access to FileNet Content Services

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Configure environment:
```bash
cp .env.example .env
# Edit .env with your settings
```

3. Run the application:
```bash
python app.py
```

4. Open browser:
```
http://localhost:5000
```

## Usage

1. Enter a document GUID or path in the input field
2. Click "Get Properties"
3. View the document properties displayed in the UI

## Project Structure

```
document_property_viewer/
├── app.py                 # Flask backend
├── requirements.txt       # Python dependencies
├── .env.example          # Environment configuration template
├── README.md             # This file
├── static/
│   ├── css/
│   │   └── style.css     # UI styles
│   └── js/
│       └── app.js        # Frontend JavaScript
└── templates/
    └── index.html        # Main UI template
```

## API Endpoints

- `GET /` - Main UI page
- `POST /api/get-properties` - Get document properties
  - Request: `{"identifier": "document-guid-or-path"}`
  - Response: `{"success": true, "data": {...}}`

## MCP Tools Used

- `get_document_properties` (Core server) - Get basic document properties
- `property_extraction` (Property Extraction server) - Get class-specific properties with text extract

## License

Apache 2.0