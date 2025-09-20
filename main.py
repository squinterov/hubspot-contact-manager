from fastapi import FastAPI, Request, Form, HTTPException, Header, Query, Path
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from hubspot_client import HubSpotClient
from models import ContactCreate, ContactResponse, WebhookEvent
from typing import List, Optional
import os
import hashlib
import hmac
from datetime import datetime

app = FastAPI(
    title="HubSpot Contact Manager", 
    version="1.0.0",
    description="""
    ## HubSpot Contact Management API
    
    A modern FastAPI application that integrates with HubSpot CRM for seamless contact management.
    
    ### Features
    * **Create Contacts** - Add new contacts to HubSpot CRM
    * **Search Contacts** - Find contacts by email address
    * **List All Contacts** - Retrieve all contacts with pagination
    * **Web Interface** - User-friendly forms for contact creation
    * **Webhook Support** - Real-time notifications via ngrok tunnel
    * **Duplicate Prevention** - Automatic detection of existing contacts
    
    ### Authentication
    This API uses HubSpot Private App tokens for authentication. Configure your token in the environment variables.
    
    ### Rate Limits
    - Contact creation: Standard HubSpot API limits apply
    - Contact retrieval: Max 1000 contacts per request
    - Search operations: No specific limits
    
    ### External Links
    * [HubSpot Developer Documentation](https://developers.hubspot.com/)
    * [FastAPI Documentation](https://fastapi.tiangolo.com/)
    * [Project Repository](https://github.com/your-repo)
    """,
    contact={
        "name": "HubSpot Contact Manager",
        "url": "https://your-domain.com",
        "email": "support@your-domain.com",
    },
    license_info={
        "name": "MIT License",
        "url": "https://opensource.org/licenses/MIT",
    },
)

# Static files and templates
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# Initialize HubSpot client
hubspot_client = HubSpotClient()

@app.get("/", response_class=HTMLResponse, tags=["Web Interface"], summary="Contact Creation Form")
async def index(request: Request):
    """
    Display the main contact creation form.
    
    Returns an HTML page with a form to create new contacts in HubSpot.
    Features input validation, error handling, and modern responsive design.
    """
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/create_contact", tags=["Web Interface"], summary="Create Contact via Form")
async def create_contact(
    request: Request,
    firstname: str = Form(..., description="First name of the contact"),
    lastname: str = Form(..., description="Last name of the contact"),
    email: str = Form(..., description="Email address of the contact")
):
    """
    Create a new contact in HubSpot via web form submission.
    
    This endpoint processes form data from the web interface and creates
    a new contact in HubSpot CRM. It includes:
    
    - Input validation using Pydantic models
    - Duplicate contact detection
    - Error handling with user-friendly messages
    - Success/failure feedback via HTML templates
    
    **Form Fields:**
    - `firstname`: Contact's first name (required)
    - `lastname`: Contact's last name (required) 
    - `email`: Contact's email address (required, must be valid email)
    
    **Returns:**
    - Success page if contact created successfully
    - Error message on the form if validation fails or contact exists
    """
    try:
        # Validate input using Pydantic model
        contact_data = ContactCreate(
            firstname=firstname,
            lastname=lastname, 
            email=email
        )
        
        # Check if contact already exists
        existing_contacts = hubspot_client.get_contact_by_email(contact_data.email)
        if existing_contacts:
            return templates.TemplateResponse(
                "index.html", 
                {
                    "request": request, 
                    "error": "A contact with this email already exists",
                    "firstname": firstname,
                    "lastname": lastname,
                    "email": email
                }
            )
        
        # Create contact
        result = hubspot_client.create_contact(
            contact_data.email, 
            contact_data.firstname, 
            contact_data.lastname
        )
        
        if result['success']:
            return templates.TemplateResponse(
                "success.html", 
                {
                    "request": request,
                    "firstname": contact_data.firstname,
                    "lastname": contact_data.lastname,
                    "email": contact_data.email
                }
            )
        else:
            return templates.TemplateResponse(
                "index.html", 
                {
                    "request": request, 
                    "error": f"Error creating contact: {result['error']}",
                    "firstname": firstname,
                    "lastname": lastname,
                    "email": email
                }
            )
            
    except ValueError as e:
        return templates.TemplateResponse(
            "index.html", 
            {
                "request": request, 
                "error": str(e),
                "firstname": firstname,
                "lastname": lastname,
                "email": email
            }
        )

@app.post("/webhook/hubspot", tags=["Webhooks"], summary="HubSpot Webhook Handler")
async def hubspot_webhook(
    request: Request,
    events: List[WebhookEvent],
    x_hubspot_signature_v3: Optional[str] = Header(None, description="HubSpot webhook signature for verification")
):
    """
    Handle incoming webhook notifications from HubSpot.
    
    This endpoint receives real-time notifications when contacts are:
    - Created
    - Updated (property changes)
    - Deleted
    
    **Security:**
    - Webhook signature verification (if secret is configured)
    - Validates incoming event structure
    
    **Supported Events:**
    - `contact.creation`: New contact created
    - `contact.propertyChange`: Contact property updated
    - `contact.deletion`: Contact deleted
    
    **Setup:**
    1. Configure webhook URL in HubSpot: `https://your-ngrok-url.ngrok.io/webhook/hubspot`
    2. Set webhook secret in environment variables
    3. Select desired event types in HubSpot webhook settings
    
    **Response:**
    Returns event processing summary with timestamps and status.
    """
    try:
        # Verify webhook signature if secret is configured
        webhook_secret = os.getenv('HUBSPOT_WEBHOOK_SECRET')
        if webhook_secret and x_hubspot_signature_v3:
            body = await request.body()
            expected_signature = hmac.new(
                webhook_secret.encode(),
                body,
                hashlib.sha256
            ).hexdigest()
            
            if not hmac.compare_digest(x_hubspot_signature_v3, expected_signature):
                raise HTTPException(status_code=401, detail="Invalid webhook signature")
        
        # Process webhook events
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print(f"[{timestamp}] 🔗 Webhook received via ngrok: {len(events)} events")
        
        processed_events = []
        for event in events:
            event_info = {
                "type": event.subscriptionType,
                "object_id": event.objectId,
                "timestamp": timestamp
            }
            
            if event.subscriptionType == 'contact.creation':
                print(f"✅ New contact created: ID {event.objectId}")
                event_info["message"] = "Contact created"
                
            elif event.subscriptionType == 'contact.propertyChange':
                print(f"🔄 Contact {event.objectId} property '{event.propertyName}' changed")
                event_info["property"] = event.propertyName
                event_info["message"] = f"Property {event.propertyName} updated"
                
            elif event.subscriptionType == 'contact.deletion':
                print(f"🗑️ Contact deleted: ID {event.objectId}")
                event_info["message"] = "Contact deleted"
            
            processed_events.append(event_info)
        
        return {
            "status": "success", 
            "processed": len(events),
            "events": processed_events,
            "timestamp": timestamp,
            "tunnel": "ngrok"
        }
        
    except Exception as e:
        print(f"❌ Webhook processing error: {e}")
        raise HTTPException(status_code=400, detail=f"Webhook processing failed: {str(e)}")

@app.get("/webhook/test", tags=["Webhooks"], summary="Test Webhook Endpoint")
async def webhook_test():
    """
    Test endpoint to verify ngrok tunnel connectivity.
    
    Use this endpoint to verify that your ngrok tunnel is properly configured
    and that HubSpot can reach your webhook endpoints.
    
    **Usage:**
    - Test locally: `curl http://localhost:8000/webhook/test`
    - Test via ngrok: `curl https://your-ngrok-url.ngrok.io/webhook/test`
    
    **Returns:**
    Status information including timestamp and tunnel verification.
    """
    return {
        "status": "✅ Webhook endpoint accessible via ngrok", 
        "timestamp": datetime.now().isoformat(),
        "framework": "FastAPI",
        "tunnel": "ngrok"
    }

@app.post("/api/contacts", response_model=ContactResponse, tags=["API Endpoints"], summary="Create Contact via API")
async def create_contact_api(contact: ContactCreate):
    """
    Create a new contact in HubSpot via REST API.
    
    **Request Body:**
    - **email**: Valid email address (required, unique)
    - **firstname**: Contact's first name (required)
    - **lastname**: Contact's last name (required)
    
    **Example Request:**
    ```json
    {
        "email": "john.doe@example.com",
        "firstname": "John",
        "lastname": "Doe"
    }
    ```
    
    **Response:**
    Returns a ContactResponse object with:
    - `success`: Boolean indicating creation success
    - `contact_id`: HubSpot contact ID (if successful)
    
    **Example Response:**
    ```json
    {
        "success": true,
        "contact_id": "12345"
    }
    ```
    
    **Validation:**
    - Email format validation via Pydantic
    - Duplicate email check before creation
    - Required field validation for all parameters
    
    **Error Responses:**
    - `409`: Contact with email already exists
    - `400`: Invalid contact data or HubSpot API error
    - `422`: Validation error (invalid email format, missing fields)
    
    **Use Cases:**
    - Programmatic contact creation from external systems
    - Bulk contact imports with error handling
    - Integration with forms, CRM systems, or marketing automation
    """
    # Check if contact already exists
    existing_contacts = hubspot_client.get_contact_by_email(contact.email)
    if existing_contacts:
        raise HTTPException(
            status_code=409, 
            detail="A contact with this email already exists"
        )
    
    # Create contact
    result = hubspot_client.create_contact(
        contact.email, 
        contact.firstname, 
        contact.lastname
    )
    
    if result['success']:
        return ContactResponse(success=True, contact_id=result['contact_id'])
    else:
        raise HTTPException(status_code=400, detail=result['error'])

@app.get("/api/contacts/search/{email}", tags=["API Endpoints"], summary="Search Contact by Email")
async def search_contact_api(email: str = Path(..., description="Email address to search for in HubSpot contacts")):
    """
    Search for contacts in HubSpot by email address.
    
    **Parameters:**
    - **email**: Email address to search for (path parameter)
    
    **Returns:**
    JSON object containing:
    - `found`: Boolean indicating if any contacts were found
    - `count`: Number of matching contacts
    - `contacts`: Array of contact objects with full properties
    
    **Example Response:**
    ```json
    {
        "found": true,
        "count": 1,
        "contacts": [
            {
                "id": "12345",
                "properties": {
                    "email": "john@example.com",
                    "firstname": "John",
                    "lastname": "Doe"
                },
                "created_at": "2024-01-15T10:30:00",
                "updated_at": "2024-01-15T10:30:00"
            }
        ]
    }
    ```
    
    **Use Cases:**
    - Check if contact exists before creating new one
    - Retrieve contact details for updates
    - Validate email addresses in your system
    
    **Error Responses:**
    - `404`: Contact not found (returns found: false, count: 0)
    - `500`: HubSpot API connection error
    """
    contacts = hubspot_client.get_contact_by_email(email)
    
    # Convert contacts to simple dict format to avoid JSON serialization issues
    simplified_contacts = []
    for contact in contacts:
        simplified_contact = {
            "id": str(contact.id),
            "properties": contact.properties if hasattr(contact, 'properties') else {},
            "created_at": str(contact.created_at) if hasattr(contact, 'created_at') else None,
            "updated_at": str(contact.updated_at) if hasattr(contact, 'updated_at') else None
        }
        simplified_contacts.append(simplified_contact)
    
    return {
        "found": len(contacts) > 0, 
        "count": len(contacts),
        "contacts": simplified_contacts
    }

@app.get("/api/contacts", tags=["API Endpoints"], summary="Get All Contacts (API)")
async def get_all_contacts_api(limit: int = Query(default=100, ge=1, le=1000, description="Maximum number of contacts to retrieve (1-1000)")):
    """
    Retrieve all contacts from HubSpot via REST API.
    
    **Parameters:**
    - **limit**: Maximum number of contacts to return (1-1000)
    
    **Returns:**
    JSON object containing:
    - `total`: Total number of contacts retrieved
    - `limit`: Applied limit parameter
    - `contacts`: Array of contact objects with id, properties, timestamps
    
    **Example Response:**
    ```json
    {
        "total": 25,
        "limit": 100,
        "contacts": [
            {
                "id": "12345",
                "properties": {
                    "email": "john@example.com",
                    "firstname": "John",
                    "lastname": "Doe"
                },
                "created_at": "2024-01-15T10:30:00",
                "updated_at": "2024-01-15T10:30:00"
            }
        ]
    }
    ```
    
    **Error Responses:**
    - `400`: Limit exceeds maximum allowed (1000)
    - `500`: HubSpot API connection error
    """
    if limit > 1000:  # Set a reasonable maximum to prevent API abuse
        raise HTTPException(status_code=400, detail="Limit cannot exceed 1000")
    
    contacts = hubspot_client.get_all_contacts(limit=limit)
    
    # Convert contacts to simple dict format to avoid JSON serialization issues
    simplified_contacts = []
    for contact in contacts:
        simplified_contact = {
            "id": str(contact.id),
            "properties": contact.properties if hasattr(contact, 'properties') else {},
            "created_at": str(contact.created_at) if hasattr(contact, 'created_at') else None,
            "updated_at": str(contact.updated_at) if hasattr(contact, 'updated_at') else None
        }
        simplified_contacts.append(simplified_contact)
    
    return {
        "total": len(contacts),
        "limit": limit,
        "contacts": simplified_contacts
    }

@app.get("/api/health", tags=["System"], summary="Service Health Check")
async def health_check():
    """
    Health check endpoint for monitoring service status.
    
    **Purpose:**
    Provides service health information for monitoring, load balancers, and deployment verification.
    
    **Returns:**
    JSON object containing:
    - `status`: Service health status ("healthy")
    - `timestamp`: Current server timestamp in ISO format
    - `service`: Service name and description
    - `tunnel`: Tunnel service being used (ngrok)
    
    **Example Response:**
    ```json
    {
        "status": "healthy",
        "timestamp": "2024-01-15T10:30:00.123456",
        "service": "HubSpot Contact Manager",
        "tunnel": "ngrok"
    }
    ```
    
    **Use Cases:**
    - Kubernetes/Docker health checks
    - Load balancer health monitoring
    - Deployment verification after updates
    - Service discovery and monitoring systems
    
    **HTTP Status:**
    - `200`: Service is healthy and operational
    """
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "service": "HubSpot Contact Manager",
        "tunnel": "ngrok"
    }

@app.get("/contacts", response_class=HTMLResponse, tags=["Web Interface"], summary="View All Contacts (HTML Table)")
async def view_contacts(
    request: Request, 
    limit: int = Query(default=20, ge=1, le=100, description="Maximum number of contacts to display (1-100)")
):
    """
    Display all contacts in a responsive HTML table format.
    
    **Purpose:**
    Web interface for viewing HubSpot contacts in a user-friendly table layout with styling.
    
    **Parameters:**
    - **limit**: Number of contacts to display (max 100 for performance)
    
    **Features:**
    - Responsive HTML table with professional styling
    - Displays ID, First Name, Last Name, Email, Created Date
    - Hover effects and modern design
    - Navigation links to home, API data, and documentation
    - Automatic limit enforcement for web performance
    
    **Returns:**
    HTML page with embedded CSS styling and contact data table.
    
    **Navigation:**
    - 🏠 Back to Home - Returns to contact creation form
    - 📊 JSON Data - Opens API endpoint with same data
    - 📚 API Documentation - Opens FastAPI auto-generated docs
    
    **Usage:**
    Access via browser at `/contacts` for human-readable contact listing.
    Ideal for administrators and users who prefer web interfaces over API calls.
    """
    if limit > 100:  # Reasonable limit for web display
        limit = 100
    
    contacts = hubspot_client.get_all_contacts(limit=limit)
    
    # Prepare contacts for template
    contact_list = []
    for contact in contacts:
        contact_data = {
            "id": str(contact.id),
            "firstname": contact.properties.get("firstname", "N/A"),
            "lastname": contact.properties.get("lastname", "N/A"),
            "email": contact.properties.get("email", "N/A"),
            "created": contact.properties.get("createdate", "N/A")[:10] if contact.properties.get("createdate") else "N/A"  # Just date part
        }
        contact_list.append(contact_data)
    
    # Create simple HTML template inline for contacts view
    html_content = f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>All Contacts - HubSpot Contact Manager</title>
        <link rel="stylesheet" href="/static/style.css">
        <style>
            .contacts-table {{
                width: 100%;
                border-collapse: collapse;
                margin: 20px 0;
                background: white;
                border-radius: 8px;
                overflow: hidden;
                box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            }}
            .contacts-table th,
            .contacts-table td {{
                padding: 12px;
                text-align: left;
                border-bottom: 1px solid #e5e7eb;
            }}
            .contacts-table th {{
                background: linear-gradient(135deg, #ff7a59 0%, #ff6b47 100%);
                color: white;
                font-weight: 600;
            }}
            .contacts-table tr:hover {{
                background-color: #f8fafc;
            }}
            .container {{
                max-width: 1200px;
            }}
            .contact-id {{
                font-family: monospace;
                font-size: 0.9em;
                color: #666;
            }}
        </style>
    </head>
    <body>
        <div class="container">
            <h1>👥 All Contacts</h1>
            <p class="subtitle">HubSpot CRM Integration - {len(contact_list)} contacts (limit: {limit})</p>
            
            <table class="contacts-table">
                <thead>
                    <tr>
                        <th>ID</th>
                        <th>First Name</th>
                        <th>Last Name</th>
                        <th>Email</th>
                        <th>Created Date</th>
                    </tr>
                </thead>
                <tbody>
    """
    
    for contact in contact_list:
        html_content += f"""
                    <tr>
                        <td class="contact-id">{contact['id']}</td>
                        <td>{contact['firstname']}</td>
                        <td>{contact['lastname']}</td>
                        <td>{contact['email']}</td>
                        <td>{contact['created']}</td>
                    </tr>
        """
    
    html_content += f"""
                </tbody>
            </table>
            
            <div class="api-links">
                <p><a href="/">🏠 Back to Home</a></p>
                <p><a href="/api/contacts?limit={limit}" target="_blank">📊 JSON Data</a></p>
                <p><a href="/docs" target="_blank">📚 API Documentation</a></p>
            </div>
        </div>
    </body>
    </html>
    """
    
    return HTMLResponse(content=html_content)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
