# Email & Calendar AI Processing Backend

A comprehensive FastAPI backend that integrates all email processing and calendar management functionalities from `mail.py` and calendar services into a modern, scalable API architecture.

## 🚀 Features

### Email Processing
- **AI-Powered Classification**: Multi-dimensional email categorization with confidence scoring
- **Smart Summarization**: Extract key points, action items, and deadlines
- **Intent Analysis**: Determine email intent and response requirements
- **Draft Generation**: Generate personalized response drafts
- **IMAP Integration**: Fetch emails from email servers
- **Batch Processing**: Process multiple emails concurrently
- **Learning Engine**: Continuous improvement from user feedback

### Calendar Management
- **Google Calendar Integration**: Full CRUD operations for events
- **Smart Scheduling**: Conflict detection and free time finding
- **AI-Powered Scheduling**: Natural language command processing
- **Meeting Summarization**: AI-powered meeting notes analysis
- **Multi-Calendar Support**: Manage multiple calendars
- **Timezone Handling**: Automatic timezone conversion

### AI Capabilities
- **Natural Language Processing**: Parse scheduling commands
- **Email Intelligence**: Classification, summarization, intent analysis
- **Personalization**: User preference learning and adaptation
- **Confidence Scoring**: Explainable AI with reasoning

### Analytics & Reporting
- **Performance Metrics**: Processing times, success rates, error rates
- **Learning Insights**: AI improvement tracking and patterns
- **User Behavior Analysis**: Usage patterns and preferences
- **Comparative Analysis**: Performance comparison across time periods

## 📁 Project Structure

```
backend/
├── app/
│   └── main.py                 # FastAPI application entry point
├── api/
│   ├── routers/                # API route handlers
│   │   ├── email_router.py     # Email processing endpoints
│   │   ├── calendar_router.py  # Calendar management endpoints
│   │   ├── ai_router.py        # AI processing endpoints
│   │   ├── analytics_router.py # Analytics and reporting endpoints
│   │   └── health_router.py    # Health check endpoints
│   ├── schemas/                # Pydantic models for validation
│   │   ├── email_schemas.py    # Email-related schemas
│   │   └── calendar_schemas.py # Calendar-related schemas
│   └── deps/                   # Dependency injection
│       ├── services.py         # Service dependencies
│       └── database.py         # Database dependencies
├── services/                   # Business logic services
│   ├── enhanced_email_processor.py
│   ├── calendar_service.py
│   ├── scheduler_service.py
│   ├── ai_service.py
│   └── learning_service.py
├── models/                     # Data models
│   ├── email_models.py
│   └── calendar_models.py
├── database/                   # Database management
│   └── db_manager.py
├── utils/                      # Utility functions
│   └── logger.py
├── config.py                   # Configuration settings
├── requirements.txt            # Python dependencies
├── start_server.py            # Server startup script
└── README_FASTAPI.md          # This file
```

## 🛠️ Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd backend
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables**
   Create a `.env` file in the backend directory:
   ```env
   # API Keys
   GEMINI_API_KEY=your_gemini_api_key
   GROK_API_KEY=your_grok_api_key
   GOOGLE_API_KEY=your_google_api_key

   # Email Configuration
   IMAP_USERNAME=your_email@gmail.com
   IMAP_PASSWORD=your_app_password
   IMAP_SERVER=imap.gmail.com
   IMAP_PORT=993

   # SMTP Configuration
   EMAIL_SERVER=smtp.gmail.com
   EMAIL_USERNAME=your_email@gmail.com
   EMAIL_PASSWORD=your_app_password
   EMAIL_PORT=587

   # Google Calendar Configuration
   GOOGLE_CALENDAR_CREDENTIALS_FILE=credentials_file.json
   GOOGLE_CALENDAR_TOKEN_FILE=token.pickle
   SCOPES=https://www.googleapis.com/auth/calendar
   DEFAULT_TIMEZONE=Asia/Kolkata
   ```

4. **Set up Google Calendar credentials**
   - Download `credentials_file.json` from Google Cloud Console
   - Place it in the backend directory
   - The first run will prompt for OAuth authentication

## 🚀 Running the Server

### Development Mode
```bash
python start_server.py
```

### Production Mode
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

### Using Docker (if available)
```bash
docker build -t email-calendar-backend .
docker run -p 8000:8000 email-calendar-backend
```

## 📚 API Documentation

Once the server is running, visit:
- **Interactive API Docs**: http://localhost:8000/docs
- **ReDoc Documentation**: http://localhost:8000/redoc
- **OpenAPI Schema**: http://localhost:8000/openapi.json

## 🔌 API Endpoints

### Email Processing (`/api/v1/emails/`)
- `POST /process` - Process single email with AI
- `POST /batch-process` - Process multiple emails
- `GET /fetch` - Fetch emails from IMAP
- `GET /review` - Get emails requiring human review
- `POST /feedback` - Provide feedback for AI improvement
- `GET /stats` - Get processing statistics
- `GET /quick-responses` - Get response suggestions
- `PUT /preferences` - Update user preferences
- `GET /search` - Search processed emails

### Calendar Management (`/api/v1/calendar/`)
- `GET /calendars` - List available calendars
- `POST /events` - Create calendar event
- `GET /events` - List calendar events
- `GET /events/{event_id}` - Get specific event
- `PUT /events/{event_id}` - Update event
- `DELETE /events/{event_id}` - Delete event
- `POST /free-time` - Find available time slots
- `POST /conflicts` - Detect scheduling conflicts
- `POST /ai-schedule` - AI-powered scheduling
- `POST /summarize-meeting` - Summarize meeting notes
- `GET /today` - Get today's events
- `GET /upcoming` - Get upcoming events

### AI Processing (`/api/v1/ai/`)
- `POST /classify-email` - Classify email using AI
- `POST /summarize-email` - Summarize email content
- `POST /analyze-intent` - Analyze email intent
- `POST /generate-draft` - Generate email response draft
- `POST /schedule` - AI-powered scheduling
- `POST /summarize-meeting` - Summarize meeting notes
- `POST /parse-command` - Parse natural language command
- `GET /quick-responses` - Get response suggestions
- `POST /learn-from-feedback` - Provide feedback for learning
- `GET /processing-stats` - Get AI processing statistics
- `POST /batch-process` - Batch AI processing

### Analytics (`/api/v1/analytics/`)
- `GET /email-stats` - Email processing analytics
- `GET /calendar-stats` - Calendar usage analytics
- `GET /learning-insights` - AI learning analytics
- `GET /user-behavior` - User behavior analysis
- `GET /performance-metrics` - Performance metrics
- `GET /comparative-analysis` - Comparative analysis
- `GET /export-report` - Export analytics reports

### Health & Status (`/api/v1/health/`)
- `GET /status` - System health status
- `GET /ready` - Readiness check
- `GET /live` - Liveness check

## 🔧 Configuration

### Environment Variables
All configuration is handled through environment variables in the `.env` file:

- **API Keys**: Gemini, Grok, Google API keys
- **Email Settings**: IMAP/SMTP server configuration
- **Calendar Settings**: Google Calendar credentials and scopes
- **Database Settings**: SQLite database configuration
- **Logging**: Log level and output configuration

### Service Configuration
Services can be configured through the dependency injection system:

```python
# Example: Configure email processor with custom settings
def get_custom_email_processor() -> EnhancedEmailProcessor:
    processor = EnhancedEmailProcessor(enable_learning=True)
    processor.parallel_processing = True
    processor.max_workers = 8
    return processor
```

## 🔒 Security

### Authentication
- Google Calendar OAuth2 authentication
- API key-based authentication for AI services
- Environment variable protection for sensitive data

### CORS Configuration
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure based on your needs
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

### Rate Limiting
Consider implementing rate limiting for production use:
```python
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
```

## 📊 Monitoring & Logging

### Logging Configuration
```python
import logging
from utils.logger import get_logger

logger = get_logger(__name__)
logger.info("Application started")
```

### Health Checks
The application includes comprehensive health checks:
- Database connectivity
- Service availability
- API key validation
- External service status

### Performance Monitoring
- Request/response timing
- Error rate tracking
- Resource utilization
- AI processing metrics

## 🧪 Testing

### Running Tests
```bash
# Install test dependencies
pip install pytest pytest-asyncio httpx

# Run tests
pytest tests/

# Run with coverage
pytest --cov=app tests/
```

### Example Test
```python
import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health_check():
    response = client.get("/api/v1/health/status")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"
```

## 🚀 Deployment

### Production Considerations
1. **Environment Variables**: Use secure environment variable management
2. **Database**: Consider using PostgreSQL for production
3. **Caching**: Implement Redis for caching
4. **Load Balancing**: Use multiple workers with Gunicorn
5. **Monitoring**: Set up application monitoring (e.g., Prometheus, Grafana)
6. **Logging**: Configure structured logging for production

### Docker Deployment
```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Kubernetes Deployment
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: email-calendar-backend
spec:
  replicas: 3
  selector:
    matchLabels:
      app: email-calendar-backend
  template:
    metadata:
      labels:
        app: email-calendar-backend
    spec:
      containers:
      - name: backend
        image: email-calendar-backend:latest
        ports:
        - containerPort: 8000
        env:
        - name: GEMINI_API_KEY
          valueFrom:
            secretKeyRef:
              name: api-secrets
              key: gemini-api-key
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Ensure all tests pass
6. Submit a pull request

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For support and questions:
- Create an issue in the repository
- Check the API documentation at `/docs`
- Review the logs for error details
- Ensure all environment variables are properly configured

## 🔄 Migration from Legacy Code

This FastAPI backend integrates all functionality from:
- `mail.py` - Email fetching and processing
- `calendar_service.py` - Google Calendar operations
- `scheduler_service.py` - Smart scheduling
- `ai_service.py` - AI-powered features
- `learning_service.py` - Learning and adaptation

All original functionality is preserved and enhanced with:
- RESTful API endpoints
- Request/response validation
- Error handling
- Documentation
- Testing support
- Scalability improvements
