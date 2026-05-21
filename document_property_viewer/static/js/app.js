/**
 * Document Property Viewer - Frontend JavaScript
 * Handles UI interactions and API calls
 */

// API Configuration
const API_BASE = '';

// DOM Elements
let documentIdentifier;
let usePropertyExtraction;
let getPropertiesBtn;
let clearBtn;
let loadingSection;
let errorSection;
let resultsSection;
let errorMessage;
let statusIndicator;
let statusText;

// Initialize when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    initializeElements();
    attachEventListeners();
    checkServerHealth();
});

/**
 * Initialize DOM element references
 */
function initializeElements() {
    documentIdentifier = document.getElementById('document-identifier');
    usePropertyExtraction = document.getElementById('use-property-extraction');
    getPropertiesBtn = document.getElementById('get-properties-btn');
    clearBtn = document.getElementById('clear-btn');
    loadingSection = document.getElementById('loading-section');
    errorSection = document.getElementById('error-section');
    resultsSection = document.getElementById('results-section');
    errorMessage = document.getElementById('error-message');
    statusIndicator = document.getElementById('status-indicator');
    statusText = document.getElementById('status-text');
}

/**
 * Attach event listeners to UI elements
 */
function attachEventListeners() {
    getPropertiesBtn.addEventListener('click', handleGetProperties);
    clearBtn.addEventListener('click', handleClear);
    documentIdentifier.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') {
            handleGetProperties();
        }
    });
}

/**
 * Check MCP server health status
 */
async function checkServerHealth() {
    try {
        const response = await fetch(`${API_BASE}/api/health`);
        const data = await response.json();
        
        if (data.success) {
            statusIndicator.classList.add('healthy');
            statusText.textContent = 'MCP Server Connected';
        } else {
            statusIndicator.classList.add('unhealthy');
            statusText.textContent = 'MCP Server Disconnected';
        }
    } catch (error) {
        statusIndicator.classList.add('unhealthy');
        statusText.textContent = 'MCP Server Unreachable';
        console.error('Health check failed:', error);
    }
}

/**
 * Handle Get Properties button click
 */
async function handleGetProperties() {
    const identifier = documentIdentifier.value.trim();
    
    if (!identifier) {
        showError('Please enter a document GUID or path');
        return;
    }
    
    // Show loading state
    showLoading();
    
    // Track request start time
    const startTime = performance.now();
    
    try {
        const response = await fetch(`${API_BASE}/api/get-properties`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                identifier: identifier,
                use_property_extraction: usePropertyExtraction.checked
            })
        });
        
        // Calculate response time
        const endTime = performance.now();
        const responseTime = ((endTime - startTime) / 1000).toFixed(2);
        
        const data = await response.json();
        
        if (data.success) {
            data.data.responseTime = responseTime;
            displayResults(data.data);
        } else {
            showError(data.error || 'Failed to retrieve document properties');
        }
    } catch (error) {
        showError(`Network error: ${error.message}`);
        console.error('Error:', error);
    }
}

/**
 * Handle Clear button click
 */
function handleClear() {
    documentIdentifier.value = '';
    hideAllSections();
    documentIdentifier.focus();
}

/**
 * Show loading state
 */
function showLoading() {
    hideAllSections();
    loadingSection.style.display = 'block';
    loadingSection.classList.add('fade-in');
    getPropertiesBtn.disabled = true;
}

/**
 * Show error message
 */
function showError(message) {
    hideAllSections();
    errorMessage.textContent = message;
    errorSection.style.display = 'block';
    errorSection.classList.add('fade-in');
    getPropertiesBtn.disabled = false;
}

/**
 * Hide all result sections
 */
function hideAllSections() {
    loadingSection.style.display = 'none';
    errorSection.style.display = 'none';
    resultsSection.style.display = 'none';
}

/**
 * Display results
 */
function displayResults(data) {
    hideAllSections();
    
    // Set tool badge
    const toolBadge = document.getElementById('tool-badge');
    toolBadge.textContent = data.tool_used === 'property_extraction' 
        ? 'Property Extraction Tool' 
        : 'Core Server Tool';
    
    // Display document info
    displayDocumentInfo(data);
    
    // Display text extract if available
    if (data.text_extract) {
        displayTextExtract(data.text_extract);
    } else {
        document.getElementById('text-extract-card').style.display = 'none';
    }
    
    // Display class properties if available
    if (data.class_properties && data.class_properties.length > 0) {
        displayClassProperties(data.class_properties);
    } else {
        document.getElementById('class-properties-card').style.display = 'none';
    }
    
    // Display document properties if available
    if (data.properties) {
        displayDocumentProperties(data.properties);
    } else {
        document.getElementById('document-properties-card').style.display = 'none';
    }
    
    // Show results section
    resultsSection.style.display = 'block';
    resultsSection.classList.add('fade-in');
    getPropertiesBtn.disabled = false;
}

/**
 * Display document information
 */
function displayDocumentInfo(data) {
    const infoContainer = document.getElementById('document-info');
    infoContainer.innerHTML = '';
    
    // Add technical details section at the top
    const techDetails = document.createElement('div');
    techDetails.className = 'tech-details-section';
    techDetails.innerHTML = `
        <div class="tech-detail-row">
            <span class="tech-label">📡 MCP Server:</span>
            <span class="tech-value">IBM FileNet Content Services (localhost:8000)</span>
        </div>
        <div class="tech-detail-row">
            <span class="tech-label">🔧 Tool Used:</span>
            <span class="tech-value">${data.tool_used || 'get_document_properties'}</span>
        </div>
        <div class="tech-detail-row">
            <span class="tech-label">🆔 Document GUID:</span>
            <span class="tech-value">${data.identifier}</span>
        </div>
        <div class="tech-detail-row">
            <span class="tech-label">⏱️ Response Time:</span>
            <span class="tech-value">${data.responseTime ? data.responseTime + ' seconds' : 'N/A'}</span>
        </div>
    `;
    infoContainer.appendChild(techDetails);
    
    // Add separator
    const separator = document.createElement('hr');
    separator.style.margin = '20px 0';
    separator.style.border = 'none';
    separator.style.borderTop = '2px solid #e0e0e0';
    infoContainer.appendChild(separator);
    
    // Extract document details from properties
    let docDetails = {};
    
    if (data.properties) {
        try {
            // Parse the properties if they're in the nested format
            let props = data.properties;
            if (props.properties && Array.isArray(props.properties)) {
                // Convert array of {id, value} to object
                const propsMap = {};
                props.properties.forEach(p => {
                    propsMap[p.id] = p.value;
                });
                
                // Extract key document details
                docDetails = {
                    'Name': props.name || propsMap['Name'] || propsMap['DocumentTitle'],
                    'Class': props.className || 'Document',
                    'MIME Type': props.mimeType || propsMap['MimeType'],
                    'Content Size': formatFileSize(props.contentSize || propsMap['ContentSize']),
                    'Created': formatDate(props.dateCreated || propsMap['DateCreated']),
                    'Creator': props.creator || propsMap['Creator'],
                    'Owner': props.owner || propsMap['Owner'],
                    'Document Type': propsMap['GEJSR_DOCUMENT_TYPE'],
                    'Country': propsMap['GEJSR_DOCUMENT_COUNTRY'],
                    'Talent ID': propsMap['GEJSR_TALENTID'],
                    'Capture Source': propsMap['GEJSR_CAPTURE_SOURCE'],
                    'Version': formatVersion(props.majorVersionNumber || propsMap['MajorVersionNumber'],
                                           props.minorVersionNumber || propsMap['MinorVersionNumber'])
                };
            }
        } catch (e) {
            console.error('Error parsing document properties:', e);
        }
    }
    
    // Display the extracted details
    Object.entries(docDetails).forEach(([label, value]) => {
        if (value !== null && value !== undefined && value !== '') {
            const propertyItem = createPropertyItem(label, value);
            infoContainer.appendChild(propertyItem);
        }
    });
    
    // If no details were extracted, show basic info
    if (Object.keys(docDetails).length === 0) {
        const info = [
            { label: 'No document details available', value: 'Check server logs' }
        ];
        
        info.forEach(item => {
            const propertyItem = createPropertyItem(item.label, item.value);
            infoContainer.appendChild(propertyItem);
        });
    }
}

/**
 * Format file size in human-readable format
 */
function formatFileSize(bytes) {
    if (!bytes || bytes === 0) return '0 bytes';
    
    const sizes = ['bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(1024));
    const size = (bytes / Math.pow(1024, i)).toFixed(2);
    
    return `${bytes.toLocaleString()} bytes (~${size} ${sizes[i]})`;
}

/**
 * Format date in readable format
 */
function formatDate(dateString) {
    if (!dateString) return '';
    
    try {
        const date = new Date(dateString);
        return date.toISOString();
    } catch (e) {
        return dateString;
    }
}

/**
 * Format version number
 */
function formatVersion(major, minor) {
    if (major === null || major === undefined) return '';
    if (minor === null || minor === undefined) minor = 0;
    return `${major}.${minor} (Major: ${major}, Minor: ${minor})`;
}

/**
 * Display text extract
 */
function displayTextExtract(textExtract) {
    const card = document.getElementById('text-extract-card');
    const content = document.getElementById('text-extract-content');
    const copyBtn = document.getElementById('copy-text-btn');
    
    content.textContent = textExtract;
    card.style.display = 'block';
    
    // Add copy functionality
    copyBtn.onclick = () => {
        navigator.clipboard.writeText(textExtract).then(() => {
            const originalText = copyBtn.innerHTML;
            copyBtn.innerHTML = '<span class="btn-icon">✅</span> Copied!';
            setTimeout(() => {
                copyBtn.innerHTML = originalText;
            }, 2000);
        });
    };
}

/**
 * Display class properties
 */
function displayClassProperties(properties) {
    const card = document.getElementById('class-properties-card');
    const container = document.getElementById('class-properties-list');
    
    container.innerHTML = '';
    
    properties.forEach(prop => {
        const propertyCard = document.createElement('div');
        propertyCard.className = 'property-card';
        
        propertyCard.innerHTML = `
            <div class="property-card-header">
                <div>
                    <div class="property-name">${escapeHtml(prop.symbolicName)}</div>
                    <div class="property-display-name">${escapeHtml(prop.displayName)}</div>
                </div>
                <div class="property-meta">
                    <span class="property-badge">${escapeHtml(prop.dataType)}</span>
                    <span class="property-badge">${escapeHtml(prop.cardinality)}</span>
                </div>
            </div>
            ${prop.descriptiveText ? `<div class="property-description">${escapeHtml(prop.descriptiveText)}</div>` : ''}
        `;
        
        container.appendChild(propertyCard);
    });
    
    card.style.display = 'block';
}

/**
 * Display document properties
 */
function displayDocumentProperties(properties) {
    const card = document.getElementById('document-properties-card');
    const container = document.getElementById('document-properties');
    
    container.innerHTML = '';
    
    // Handle different property formats
    let propsToDisplay = [];
    
    if (properties.properties && Array.isArray(properties.properties)) {
        // Format: { properties: [{identifier, value}, ...] }
        propsToDisplay = properties.properties.map(p => ({
            label: p.identifier,
            value: formatPropertyValue(p.value)
        }));
    } else if (typeof properties === 'object') {
        // Format: { key: value, ... }
        propsToDisplay = Object.entries(properties).map(([key, value]) => ({
            label: key,
            value: formatPropertyValue(value)
        }));
    }
    
    if (propsToDisplay.length > 0) {
        propsToDisplay.forEach(prop => {
            const propertyItem = createPropertyItem(prop.label, prop.value);
            container.appendChild(propertyItem);
        });
        card.style.display = 'block';
    } else {
        card.style.display = 'none';
    }
}

/**
 * Create a property item element
 */
function createPropertyItem(label, value) {
    const item = document.createElement('div');
    item.className = 'property-item';
    
    const labelDiv = document.createElement('div');
    labelDiv.className = 'property-label';
    labelDiv.textContent = label;
    
    const valueDiv = document.createElement('div');
    valueDiv.className = 'property-value';
    
    if (value === null || value === undefined || value === '') {
        valueDiv.textContent = '(empty)';
        valueDiv.classList.add('empty');
    } else {
        valueDiv.textContent = value;
    }
    
    item.appendChild(labelDiv);
    item.appendChild(valueDiv);
    
    return item;
}

/**
 * Format property value for display
 */
function formatPropertyValue(value) {
    if (value === null || value === undefined) {
        return '(empty)';
    }
    
    if (typeof value === 'object') {
        return JSON.stringify(value, null, 2);
    }
    
    return String(value);
}

/**
 * Escape HTML to prevent XSS
 */
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// Made with Bob
