# FastAPI Backend Template 🚀

[![Python](https://img.shields.io/badge/python-3.12+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104.1-009688.svg)](https://fastapi.tiangolo.com)
[![Docker](https://img.shields.io/badge/docker-enabled-blue.svg)](https://www.docker.com)

A production-ready FastAPI backend template with authentication, database integration, testing framework, and Docker support. This template provides a solid foundation for building scalable REST APIs with modern Python technologies.

## 🌟 Features

### 🔐 Authentication & Security
- **JWT Authentication** with secure cookie-based sessions
- **Password hashing** using bcrypt
- **Middleware-based authentication** with customizable public endpoints
- **CORS configuration** for cross-origin requests
- **Environment-based security settings** (dev/prod modes)

### 🗄️ Database & ORM
- **SQLAlchemy 2.0** with async support
- **Alembic migrations** for database versioning
- **PostgreSQL** as primary database
- **Generic CRUD operations** with reusable base classes
- **Database session management** with dependency injection

### 🏗️ Architecture & Structure
- **Modular architecture** with separated concerns
- **Service layer pattern** for business logic
- **Pydantic schemas** for request/response validation
- **Custom exception handling** with structured error responses
- **Comprehensive logging** with Loguru
- **Configuration management** with environment variables

### 🧪 Testing Framework
- **Pytest integration** with comprehensive fixtures
- **Test database isolation** for reliable testing
- **Authentication mocking** for protected endpoint testing
- **Unit and integration tests** with examples
- **Test coverage reporting** ready

### 🐳 DevOps & Deployment
- **Docker containerization** with multi-stage builds
- **Docker Compose** for local development with PostgreSQL
- **Environment configuration** with .env files
- **Production-ready settings** with security considerations
- **Health check endpoints** for monitoring

### 📚 API Documentation
- **Automatic OpenAPI/Swagger** documentation
- **Interactive API testing** interface
- **Comprehensive endpoint coverage** with proper HTTP status codes
- **Request/response examples** and validation

## 🚀 Quick Start

### Prerequisites

- Python 3.12+
- Docker & Docker Compose (optional but recommended)
- PostgreSQL (if not using Docker)

### 1. Clone the Template

```bash
git clone https://github.com/Blockstak/fastapi-backend-template.git
cd fastapi-backend-template
```

### 2. Environment Setup

```bash
# Copy environment template
cp backend/.env.example backend/.env

# Edit environment variables
nano backend/.env
```

Required environment variables:
```env
APP_ENV=dev
HOST_NAME=localhost
SECRET_KEY=your-super-secret-key-here
ALLOWED_ORIGINS=["http://localhost:3000"]
SQLALCHEMY_DATABASE_URI=postgresql://user:password@localhost:5432/your_db
OPENAI_API_KEY=your_openai_api_key_here  # Optional
```

### 3. Installation Methods

#### Option A: Docker (Recommended)

```bash
cd backend
docker-compose up --build
```

The API will be available at `http://localhost:5000`

#### Option B: Local Development

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run database migrations
alembic upgrade head

# Start the server
python main.py
```

### 4. Verify Installation

Visit `http://localhost:5000/docs` to see the interactive API documentation.

## 📁 Project Structure

```
fastapi-backend-template/
├── backend/
│   ├── app/
│   │   ├── alembic/           # Database migrations
│   │   ├── api/               # API route handlers
│   │   │   └── user.py        # User management endpoints
│   │   ├── db/                # Database configuration
│   │   │   ├── base_class.py  # SQLAlchemy base classes
│   │   │   ├── crud.py        # Generic CRUD operations
│   │   │   └── session.py     # Database session management
│   │   ├── middlewares/       # Custom middleware
│   │   │   └── auth.py        # Authentication middleware
│   │   ├── models/            # SQLAlchemy models
│   │   │   └── user.py        # User database model
│   │   ├── schemas/           # Pydantic schemas
│   │   │   └── user.py        # User request/response schemas
│   │   ├── services/          # Business logic layer
│   │   │   └── user.py        # User authentication service
│   │   ├── utils/             # Utility functions
│   │   │   ├── exceptions.py  # Custom exceptions
│   │   │   └── traceback_logger.py
│   │   └── routes.py          # Route registration
│   ├── core/                  # Core configuration
│   │   ├── config.py          # Settings and configuration
│   │   ├── constants.py       # Application constants
│   │   └── logging.py         # Logging configuration
│   ├── tests/                 # Test suite
│   │   ├── conftest.py        # Pytest fixtures
│   │   ├── test_user_service.py    # Service unit tests
│   │   ├── test_api_endpoints.py   # API integration tests
│   │   └── README.md          # Testing documentation
│   ├── main.py                # Application entry point
│   ├── requirements.txt       # Python dependencies
│   ├── Dockerfile             # Container configuration
│   ├── docker-compose.yml     # Multi-service setup
│   └── alembic.ini           # Alembic configuration
└── README.md                 # This file
```

## 🔧 API Endpoints

### Authentication
- `POST /v1/auth/register` - User registration
- `POST /v1/auth/login` - User login (sets HTTP-only cookie)
- `POST /v1/auth/logout` - User logout
- `GET /v1/auth/me` - Get current user info

### User Management (Protected)
- `GET /v1/users/` - List users (paginated)
- `POST /v1/users/` - Create new user
- `GET /v1/users/{user_id}` - Get user by ID
- `PUT /v1/users/{user_id}` - Update user
- `DELETE /v1/users/{user_id}` - Delete user

### System
- `GET /health-check` - Health check endpoint
- `GET /docs` - Interactive API documentation (dev mode only)

## 🧪 Testing

The template includes a comprehensive testing framework:

```bash
cd backend

# Run all tests
pytest

# Run with coverage
pytest --cov=app tests/

# Run specific test files
pytest tests/test_user_service.py -v
pytest tests/test_api_endpoints.py -v

# Run tests in watch mode (with pytest-watch)
ptw tests/
```

### Test Categories

- **Unit Tests**: Service layer testing (`test_user_service.py`)
- **Integration Tests**: API endpoint testing (`test_api_endpoints.py`)
- **Authentication Tests**: Login/logout flows and protected endpoints
- **Error Handling Tests**: Validation and exception scenarios

## 🔒 Security Features

### Password Security
- **bcrypt hashing** with salt for password storage
- **JWT tokens** with configurable expiration
- **Secure cookie settings** (HttpOnly, Secure in production)

### Authentication Flow
1. User registers/logs in with email and password
2. Server validates credentials and creates JWT token
3. Token stored in HTTP-only cookie
4. Subsequent requests authenticated via cookie
5. Logout clears the authentication cookie

### Environment-based Security
- **Production mode** disables debug features
- **CORS configuration** restricts allowed origins
- **Secret key management** via environment variables

## 🐳 Docker Deployment

### Local Development
```bash
docker-compose up --build
```

### Production Deployment
```bash
# Build production image
docker build -t my-fastapi-app .

# Run with production settings
docker run -p 5000:5000 --env-file .env my-fastapi-app
```

### Environment Variables for Production
```env
APP_ENV=prod
HOST_NAME=your-domain.com
SECRET_KEY=your-production-secret-key
ALLOWED_ORIGINS=["https://your-frontend.com"]
SQLALCHEMY_DATABASE_URI=postgresql://user:pass@db:5432/prod_db
```

## 🔧 Configuration

### Core Settings (`core/config.py`)
- **Database connection** string
- **JWT secret** and algorithm
- **CORS origins** whitelist
- **Environment mode** (dev/prod)

### Constants (`core/constants.py`)
- **API documentation** settings
- **Public endpoints** configuration
- **Error messages** and status codes
- **File upload** configurations

### Middleware Configuration
- **Authentication middleware** with public endpoint bypass
- **CORS middleware** for cross-origin requests
- **GZip compression** for response optimization

## 📊 Database Migrations

Create and apply database migrations:

```bash
# Create a new migration
alembic revision --autogenerate -m "Add user table"

# Apply migrations
alembic upgrade head

# Downgrade migrations
alembic downgrade -1

# Show current revision
alembic current

# Show migration history
alembic history
```

## 🔍 Monitoring & Logging

### Logging Configuration
- **Structured logging** with Loguru
- **Request/response logging** in development
- **Error tracking** with stack traces
- **Performance metrics** ready

### Health Monitoring
- **Health check endpoint** for load balancer probes
- **Database connection** health verification
- **Custom health checks** can be added

## 🚀 Extending the Template

### Adding New Features

1. **Create Model** (`app/models/`)
```python
from sqlalchemy import Column, Integer, String
from app.db.base_class import Base

class MyModel(Base):
    __tablename__ = "my_table"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
```

2. **Create Schema** (`app/schemas/`)
```python
from pydantic import BaseModel

class MyModelCreate(BaseModel):
    name: str

class MyModelRead(MyModelCreate):
    id: int
```

3. **Create Service** (`app/services/`)
```python
from app.db.crud import CRUDBase
from app.models.my_model import MyModel

class MyService:
    def __init__(self):
        self.crud = CRUDBase(model=MyModel)
```

4. **Create API Routes** (`app/api/`)
```python
from fastapi import APIRouter, Depends
from app.services.my_service import MyService

router = APIRouter(prefix="/my-feature", tags=["MyFeature"])

@router.get("/")
def list_items(service: MyService = Depends()):
    return service.crud.get_multi(db)
```

5. **Register Routes** (`app/routes.py`)
```python
from app.api.my_feature import router as my_feature_router
router.include_router(my_feature_router)
```

### Adding External Services

1. **Add to requirements.txt**
2. **Create service class** in `app/services/`
3. **Add configuration** in `core/config.py`
4. **Write tests** in `tests/`

## 📚 Best Practices

### Code Organization
- **Separation of concerns** (models, schemas, services, APIs)
- **Dependency injection** for testability
- **Error handling** with custom exceptions
- **Type hints** throughout the codebase

### Database
- **Use migrations** for schema changes
- **Index important** columns
- **Validate data** at the Pydantic level
- **Use transactions** for data consistency

### Security
- **Never commit** secrets to version control
- **Use environment variables** for configuration
- **Implement rate limiting** for production
- **Validate all inputs** with Pydantic

### Testing
- **Write tests** for all new features
- **Use fixtures** for test data
- **Mock external services** in tests
- **Maintain good coverage** (aim for 80%+)

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 Troubleshooting

### Common Issues

**Database Connection Error**
```bash
# Check if PostgreSQL is running
docker-compose ps

# View logs
docker-compose logs postgres
```

**Migration Issues**
```bash
# Reset database (development only)
alembic downgrade base
alembic upgrade head
```

**Import Errors**
```bash
# Set PYTHONPATH
export PYTHONPATH="${PYTHONPATH}:/path/to/backend"
```

### Getting Help

- Check the [Issues](https://github.com/Blockstak/fastapi-backend-template/issues) page
- Review the test files for usage examples
- Check FastAPI [documentation](https://fastapi.tiangolo.com)

## 🙏 Acknowledgments

- [FastAPI](https://fastapi.tiangolo.com) for the amazing web framework
- [SQLAlchemy](https://sqlalchemy.org) for the powerful ORM
- [Pydantic](https://pydantic-docs.helpmanual.io) for data validation
- [Alembic](https://alembic.sqlalchemy.org) for database migrations

---

**Built with ❤️ by [Blockstak](https://github.com/Blockstak)**

*Start building amazing APIs today! 🚀*
