# 🚀 HubSpot Contact Manager

> A comprehensive FastAPI application for HubSpot CRM integration with modern web interface, REST API endpoints, webhook support, and professional documentation.

## ✨ Features

- 🌐 **Modern Web Interface** - Responsive HTML forms with Bootstrap styling
- 🔌 **REST API Endpoints** - Full CRUD operations with automatic documentation
- 📊 **Contact Management** - Create, search, and list contacts with pagination
- 🔗 **HubSpot Integration** - Native API v12 support with error handling
- 🔔 **Webhook Support** - Real-time notifications with signature verification
- 🌉 **ngrok Tunneling** - Secure local development with public endpoints
- 📚 **Auto Documentation** - Interactive API docs with examples and schemas
- 🛡️ **Data Validation** - Pydantic models with email validation and error handling
- 📱 **Responsive Design** - Mobile-friendly interface with professional styling

## 🚀 Quick Start

### 1. Environment Setup
```bash
chmod +x setup.sh run.sh
./setup.sh
```

### 2. Configure Credentials
Edit `.env` file with your actual tokens:
```env
HUBSPOT_ACCESS_TOKEN=your_actual_hubspot_token
HUBSPOT_WEBHOOK_SECRET=your_webhook_secret
NGROK_AUTHTOKEN=your_actual_ngrok_authtoken
```

### 3. Launch Application
```bash
./run.sh
```

### 4. Start ngrok Tunnel (separate terminal)
```bash
ngrok http 8000
```

## 🌐 Access Points

| Interface | URL | Description |
|-----------|-----|-------------|
| 🏠 **Web Form** | http://localhost:8000 | Contact creation interface |
| 📚 **API Docs** | http://localhost:8000/docs | Interactive API documentation |
| 👥 **Contact List** | http://localhost:8000/contacts | HTML table view of all contacts |
| 🔔 **Webhook Test** | http://localhost:8000/webhook/test | Tunnel connectivity verification |
| ❤️ **Health Check** | http://localhost:8000/api/health | Service monitoring endpoint |

## 🔧 Manual Setup

If you prefer manual setup:

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Configure .env file
cp .env.example .env
# Edit .env with your tokens

# Run application
uvicorn main:app --reload --port 8000
```

## 📋 API Endpoints

### 🌐 Web Interface
| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/` | 📝 Contact creation form with validation |
| `POST` | `/create_contact` | ✅ Process form submission with duplicate checking |
| `GET` | `/contacts` | 👥 HTML table view of all contacts with styling |

### 🔌 REST API
| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/contacts` | ➕ Create contact via JSON API with validation |
| `GET` | `/api/contacts` | 📋 Get all contacts with pagination support |
| `GET` | `/api/contacts/search/{email}` | 🔍 Search contacts by email address |

### 🔔 Webhooks
| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/webhook/hubspot` | 📨 HubSpot webhook receiver with signature verification |
| `GET` | `/webhook/test` | 🧪 Test webhook endpoint for tunnel verification |

### 🛠️ System
| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/health` | ❤️ Health check for monitoring and load balancers |

## 🔗 HubSpot Integration Setup

### 1. Create HubSpot App
1. 📝 Sign up for free HubSpot account at [hubspot.com](https://hubspot.com)
2. 🔧 Navigate to **Settings** → **Integrations** → **Private Apps**
3. ➕ Click **"Create a private app"**
4. 📋 Configure required scopes:
   - ✅ `crm.objects.contacts.read` - Read contact data
   - ✅ `crm.objects.contacts.write` - Create and update contacts
5. 🔑 Copy the **Access Token** to your `.env` file

### 2. Configure Webhooks (Optional)
1. 🔗 In your HubSpot app settings, go to **Webhooks** tab
2. 🌐 Add webhook URL: `https://your-ngrok-url.ngrok.io/webhook/hubspot`
3. 📋 Select events to monitor (e.g., contact creation, updates)
4. 🔐 Copy webhook secret to `.env` file for signature verification

## 🌐 ngrok Tunnel Setup

### 1. Account Setup
1. 📝 Sign up at [ngrok.com](https://ngrok.com)
2. 🔑 Get authtoken from dashboard
3. 🔧 Add token to `.env` file: `NGROK_AUTHTOKEN=your_token`

### 2. Usage
```bash
# Start tunnel
ngrok http 8000

# Monitor tunnel (separate browser tab)
http://localhost:4040
```

### 3. Webhook Configuration
- Copy the `https://` URL from ngrok output
- Use this URL for HubSpot webhook configuration
- Format: `https://abc123.ngrok.io/webhook/hubspot`

## 📁 Project Structure

```
hubspot-contact-manager/
├── 🐍 main.py                 # FastAPI application with all endpoints
├── 🔌 hubspot_client.py       # HubSpot API v12 client wrapper
├── 📋 models.py               # Pydantic data models and validation
├── 📦 requirements.txt        # Python dependencies
├── 🔧 .env                    # Environment variables (not in git)
├── 🚀 setup.sh               # Automated setup script
├── ▶️ run.sh                  # Application launcher script
├── 🙈 .gitignore             # Git ignore patterns
├── 📚 README.md              # This documentation
├── 📁 templates/
│   ├── 🏠 index.html         # Contact creation form
│   ├── ✅ success.html       # Success confirmation page
│   └── 👥 contacts.html      # Contact list table (inline)
├── 📁 static/
│   └── 🎨 style.css          # Modern CSS styling
└── 📁 venv/                  # Virtual environment (not in git)
```

## 🛠️ Technology Stack

| Component | Technology | Version | Purpose |
|-----------|------------|---------|---------|
| 🌐 **Web Framework** | FastAPI | 0.104.1 | High-performance async API framework |
| 🔌 **CRM Integration** | HubSpot API Client | 12.0.0 | Official HubSpot Python SDK |
| 🌉 **Tunneling** | ngrok | Latest | Secure tunneling for webhooks |
| ✅ **Data Validation** | Pydantic | 2.5.0 | Data validation and serialization |
| 🎨 **Templating** | Jinja2 | Latest | HTML template rendering |
| 📧 **Email Validation** | email-validator | Latest | Email format validation |
| 🐍 **Runtime** | Python | 3.12+ | Modern Python runtime |
| 🎯 **ASGI Server** | Uvicorn | Latest | Lightning-fast ASGI server |

## 📝 Usage Examples

### 🌐 Web Interface Usage

#### Create Contact via Form
1. 🌐 Open http://localhost:8000 in your browser
2. 📝 Fill in the contact details:
   - **Email**: `john.doe@example.com`
   - **First Name**: `John`
   - **Last Name**: `Doe`
3. ✅ Click **"Create Contact"** button
4. 🎉 View success confirmation with contact ID

#### View All Contacts
1. 👥 Navigate to http://localhost:8000/contacts
2. 📊 Browse contacts in responsive HTML table
3. 🔗 Use navigation links for API data or documentation

### 🔌 API Usage Examples

#### Create Contact via REST API
```bash
curl -X POST "http://localhost:8000/api/contacts" \
     -H "Content-Type: application/json" \
     -d '{
       "firstname": "Jane",
       "lastname": "Smith", 
       "email": "jane.smith@example.com"
     }'
```

**Response:**
```json
{
  "success": true,
  "contact_id": "12345"
}
```

#### Get All Contacts
```bash
curl "http://localhost:8000/api/contacts?limit=50"
```

#### Search Contact by Email
```bash
curl "http://localhost:8000/api/contacts/search/john.doe@example.com"
```

**Response:**
```json
{
  "found": true,
  "count": 1,
  "contacts": [
    {
      "id": "12345",
      "properties": {
        "email": "john.doe@example.com",
        "firstname": "John",
        "lastname": "Doe"
      }
    }
  ]
}
```

### 🔔 Webhook Testing
```bash
# Test tunnel connectivity
curl "https://your-ngrok-url.ngrok.io/webhook/test"

# Health check
curl "http://localhost:8000/api/health"
```

## 🔒 Security Features

- 🔐 **Webhook Signature Verification** - HMAC-SHA256 validation for HubSpot webhooks
- 🌍 **Environment Variable Protection** - Sensitive data stored in `.env` (gitignored)
- ✅ **Input Validation** - Pydantic models with email format validation
- 🔒 **HTTPS Enforcement** - Secure tunneling via ngrok for webhooks
- 🛡️ **Error Handling** - Comprehensive error responses and logging
- 📋 **Data Sanitization** - Automatic JSON serialization safety

## 📊 Monitoring & Debugging

### 🖥️ Local Monitoring
- **FastAPI Logs**: Monitor terminal output for request/response logs
- **ngrok Dashboard**: http://localhost:4040 - Traffic inspection and replay
- **API Documentation**: http://localhost:8000/docs - Interactive testing
- **Health Endpoint**: http://localhost:8000/api/health - Service status

### 🔍 Troubleshooting
```bash
# Check if services are running
curl http://localhost:8000/api/health

# Test ngrok tunnel
curl https://your-ngrok-url.ngrok.io/webhook/test

# View HubSpot webhook deliveries
# Go to HubSpot app settings → Webhooks → View deliveries

# Check virtual environment
source venv/bin/activate
pip list
```

### 📈 Performance Tips
- 🚀 Use pagination for large contact lists (`?limit=100`)
- 💾 Monitor memory usage with many contacts
- 🔄 Check HubSpot API rate limits in logs
- 🌐 Use ngrok paid plan for stable URLs in production

## 🤝 Contributing

1. 🍴 Fork the repository
2. 🌿 Create feature branch: `git checkout -b feature/amazing-feature`
3. 💾 Commit changes: `git commit -m 'Add amazing feature'`
4. 📤 Push to branch: `git push origin feature/amazing-feature`
5. 📋 Open Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- 🎯 **FastAPI** - For the incredible web framework
- 🔌 **HubSpot** - For the powerful CRM API
- 🌉 **ngrok** - For secure tunneling solution
- 💖 **Open Source Community** - For continuous inspiration

---

**🚀 Built with ❤️ using FastAPI, HubSpot API v12, and ngrok**

> 💡 **Need help?** Check the [FastAPI Documentation](https://fastapi.tiangolo.com/) or [HubSpot API Docs](https://developers.hubspot.com/docs/api/overview)
