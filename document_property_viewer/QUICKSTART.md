# Document Property Viewer - Quick Start Guide

Get up and running in 5 minutes!

## Prerequisites

✅ Python 3.8 or higher installed  
✅ MCP HTTP Server running (docker-compose-http.yml)  
✅ Access to IBM FileNet Content Services

## Quick Setup (Windows)

### Step 1: Setup
```bash
cd document_property_viewer
setup.bat
```

This will:
- Create a virtual environment
- Install all dependencies
- Create .env configuration file

### Step 2: Configure (Optional)
Edit `.env` file if you need to change default settings:
```env
MCP_HTTP_URL=http://localhost:8000
FLASK_PORT=5000
```

### Step 3: Run
```bash
run.bat
```

The application will start at: **http://localhost:5000**

## Quick Setup (Linux/Mac)

### Step 1: Setup
```bash
cd document_property_viewer
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
```

### Step 2: Run
```bash
python app.py
```

## Using the Application

### 1. Enter Document Identifier
In the web UI, enter either:
- **Document GUID**: `{12345678-1234-1234-1234-123456789012}`
- **Document Path**: `/Folder/SubFolder/document.pdf`

### 2. Choose Extraction Method
- ✅ **Property Extraction** (Recommended): Gets text extract + class properties
- ⬜ **Basic Properties**: Gets only document properties

### 3. Click "Get Properties"
The application will:
1. Connect to MCP HTTP Server
2. Call the appropriate MCP tool
3. Retrieve document properties from FileNet
4. Display results in a user-friendly format

## What You'll See

### Document Information
- Document identifier
- Tool used (property_extraction or get_document_properties)
- Whether text extract is available
- Number of class properties found

### Text Extract (if available)
- Full text content extracted from the document
- OCR text if document is scanned
- Copy button to copy text to clipboard

### Available Class Properties
- List of all properties available for the document's class
- Property name, display name, data type, and cardinality
- Property descriptions

### Document Properties
- Current property values set on the document
- Organized in a grid layout
- Empty properties clearly marked

## Example Usage

### Example 1: Invoice Document
```
Input: /Invoices/INV-2024-001.pdf

Output:
- Text Extract: "INVOICE\nInvoice Number: INV-2024-001..."
- Class Properties: InvoiceNumber, InvoiceDate, Amount, Vendor...
- Document Properties: Current values for all properties
```

### Example 2: Contract Document
```
Input: {A1B2C3D4-1234-5678-9012-ABCDEF123456}

Output:
- Text Extract: "CONTRACT AGREEMENT\nThis agreement..."
- Class Properties: ContractNumber, EffectiveDate, Parties...
- Document Properties: Current contract metadata
```

## Troubleshooting

### "MCP Server Disconnected"
**Problem**: Cannot connect to MCP HTTP Server  
**Solution**: 
```bash
cd ../ibm-content-services-mcp-server-main
docker-compose -f docker-compose-http.yml up -d
```

### "Failed to retrieve document properties"
**Problem**: Document not found or access denied  
**Solution**: 
- Verify document GUID/path is correct
- Check FileNet credentials in MCP server .env
- Ensure you have access to the document

### "Property extraction failed"
**Problem**: Document doesn't have text extract  
**Solution**: 
- Uncheck "Use Property Extraction" to get basic properties only
- Or ensure document has been OCR'd in FileNet

### Port Already in Use
**Problem**: Port 5000 is already in use  
**Solution**: 
Edit `.env` and change `FLASK_PORT=5001`

## Architecture Flow

```
User Browser
    ↓
    ↓ (Enter Document GUID)
    ↓
Flask Backend (app.py)
    ↓
    ↓ (HTTP POST /api/get-properties)
    ↓
MCP HTTP Server (localhost:8000)
    ↓
    ↓ (Call property_extraction or get_document_properties)
    ↓
Docker MCP Servers
    ↓
    ↓ (GraphQL Query)
    ↓
IBM FileNet Content Services
    ↓
    ↓ (Return Properties)
    ↓
Display in UI
```

## API Endpoints

### GET /
Main UI page

### GET /api/health
Check MCP server health
```json
{
  "success": true,
  "mcp_server": {
    "status": "healthy",
    "available_servers": ["core", "property-extraction", ...]
  }
}
```

### POST /api/get-properties
Get document properties
```json
Request:
{
  "identifier": "{guid-or-path}",
  "use_property_extraction": true
}

Response:
{
  "success": true,
  "data": {
    "identifier": "...",
    "properties": {...},
    "text_extract": "...",
    "class_properties": [...],
    "tool_used": "property_extraction"
  }
}
```

## Next Steps

1. **Customize UI**: Edit `static/css/style.css` for custom styling
2. **Add Features**: Extend `app.py` with additional MCP tools
3. **Deploy**: Use production WSGI server (gunicorn, waitress)
4. **Integrate**: Connect to your existing applications

## Support

- **Documentation**: See [README.md](README.md)
- **MCP Tools**: See [PROPERTY_EXTRACTION_SERVER_TOOLS_COMPLETE.md](../PROPERTY_EXTRACTION_SERVER_TOOLS_COMPLETE.md)
- **Issues**: Check MCP server logs: `docker logs mcp-http-server`

---

**Made with ❤️ using IBM FileNet MCP Server**