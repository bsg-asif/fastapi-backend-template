import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from main import app
from app.db.base_class import Base
from app.db.crud import CRUDBase
from app.db.session import get_db
from app.models.user import User
from app.schemas.user import UserCreate, UserLogin, UserUpdate
from app.services.user import UserAuthService
from core.config import settings


# =============================================================================
# DATABASE FIXTURES
# =============================================================================

@pytest.fixture(scope="function")
def db_engine():
    """Create a test database engine."""
    splitting_db_uri = settings.SQLALCHEMY_DATABASE_URI.split("/")
    DATABASE_URL = "/".join(splitting_db_uri[0 : len(splitting_db_uri) - 1]) + "/testdb"
    engine = create_engine(DATABASE_URL)
    yield engine
    engine.dispose()


@pytest.fixture(scope="function")
def db_session(db_engine):
    """Create a new database session for a test."""
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=db_engine)
    Base.metadata.create_all(db_engine)

    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(db_engine)


@pytest.fixture
def client(db_session):
    """Create a test client with database override."""
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()


# =============================================================================
# SERVICE FIXTURES
# =============================================================================

@pytest.fixture
def user_auth_service():
    """Get UserAuthService instance."""
    return UserAuthService()


@pytest.fixture
def user_crud():
    """Get User CRUD instance."""
    return CRUDBase(model=User)


# =============================================================================
# TEST DATA FIXTURES
# =============================================================================

@pytest.fixture
def sample_user_data():
    """Sample user data for testing."""
    return {
        "email": "test@example.com",
        "username": "testuser",
        "password": "testpassword123",
        "is_active": True
    }


@pytest.fixture
def sample_user_create(sample_user_data):
    """Sample UserCreate schema for testing."""
    return UserCreate(**sample_user_data)


@pytest.fixture
def sample_user_login():
    """Sample user login data for testing."""
    return UserLogin(
        email="test@example.com",
        password="testpassword123"
    )


@pytest.fixture
def sample_user_update():
    """Sample user update data for testing."""
    return UserUpdate(
        email="updated@example.com",
        username="updateduser",
        is_active=False
    )


@pytest.fixture
def created_user(db_session, user_auth_service, sample_user_create):
    """Create a test user in the database."""
    user = user_auth_service.register_user(db_session, sample_user_create)
    return user


@pytest.fixture
def authenticated_user_data(db_session, user_auth_service, created_user, sample_user_login):
    """Create and authenticate a user, return login data."""
    login_result = user_auth_service.login(db_session, sample_user_login)
    return {
        "user": created_user,
        "access_token": login_result["access_token"],
        "login_result": login_result
    }


@pytest.fixture
def multiple_users(db_session, user_auth_service):
    """Create multiple test users."""
    users = []
    for i in range(3):
        user_data = UserCreate(
            email=f"user{i}@example.com",
            username=f"user{i}",
            password=f"password{i}",
            is_active=True
        )
        user = user_auth_service.register_user(db_session, user_data)
        users.append(user)
    return users


# =============================================================================
# AUTH & MIDDLEWARE FIXTURES
# =============================================================================

@pytest.fixture
def mock_auth_middleware(monkeypatch):
    """Mock authentication middleware."""
    async def fake_auth_middleware(self, request, call_next):
        # Skip authentication for tests
        return await call_next(request)

    monkeypatch.setattr("app.middlewares.auth.AuthMiddleware.__call__", fake_auth_middleware)


@pytest.fixture
def authenticated_client(client, authenticated_user_data):
    """Create an authenticated test client with cookies."""
    access_token = authenticated_user_data["access_token"]
    client.cookies.set("access_token", access_token)
    return client


# =============================================================================
# API ENDPOINT FIXTURES
# =============================================================================

@pytest.fixture
def auth_endpoints():
    """Authentication API endpoints."""
    return {
        "register": "/v1/auth/register",
        "login": "/v1/auth/login",
        "logout": "/v1/auth/logout",
        "me": "/v1/auth/me"
    }


@pytest.fixture
def user_endpoints():
    """User management API endpoints."""
    return {
        "list_users": "/v1/users/",
        "create_user": "/v1/users/",
        "get_user": "/v1/users/{user_id}",
        "update_user": "/v1/users/{user_id}",
        "delete_user": "/v1/users/{user_id}"
    }


@pytest.fixture
def health_check_endpoint():
    """Health check endpoint."""
    return "/health-check"


# =============================================================================
# UTILITY FIXTURES
# =============================================================================

@pytest.fixture
def jwt_secret_key():
    """JWT secret key for testing."""
    return settings.SECRET_KEY


@pytest.fixture
def password_hash_utility(user_auth_service):
    """Password hashing utilities for testing."""
    return {
        "hash_password": user_auth_service.hash_password,
        "verify_password": user_auth_service.verify_password
    }


@pytest.fixture
def jwt_utility(user_auth_service):
    """JWT utilities for testing."""
    return {
        "create_token": user_auth_service.create_access_token,
        "verify_token": user_auth_service.verify_token
    }


# =============================================================================
# MOCK FIXTURES
# =============================================================================

@pytest.fixture
def mock_settings(monkeypatch):
    """Mock settings for testing."""
    test_settings = {
        "SECRET_KEY": "test-secret-key",
        "SQLALCHEMY_DATABASE_URI": "sqlite:///./test.db",
        "APP_ENV": "test"
    }
    
    for key, value in test_settings.items():
        monkeypatch.setattr(f"core.config.settings.{key}", value)
    
    return test_settings


@pytest.fixture
def mock_logger(monkeypatch):
    """Mock logger for testing."""
    def mock_log_info(message):
        print(f"INFO: {message}")
    
    def mock_log_error(message):
        print(f"ERROR: {message}")
    
    monkeypatch.setattr("core.logging.logger.info", mock_log_info)
    monkeypatch.setattr("core.logging.logger.error", mock_log_error)


# =============================================================================
# ERROR TESTING FIXTURES
# =============================================================================

@pytest.fixture
def invalid_user_data():
    """Invalid user data for error testing."""
    return {
        "missing_email": {
            "username": "testuser",
            "password": "password123"
        },
        "invalid_email": {
            "email": "invalid-email",
            "username": "testuser", 
            "password": "password123"
        },
        "missing_password": {
            "email": "test@example.com",
            "username": "testuser"
        },
        "duplicate_email": {
            "email": "test@example.com",  # Same as sample_user_data
            "username": "different_user",
            "password": "password123"
        }
    }


@pytest.fixture
def invalid_login_data():
    """Invalid login data for error testing."""
    return {
        "wrong_password": {
            "email": "test@example.com",
            "password": "wrongpassword"
        },
        "nonexistent_user": {
            "email": "nonexistent@example.com",
            "password": "password123"
        },
        "invalid_email_format": {
            "email": "invalid-email",
            "password": "password123"
        }
    }


# =============================================================================
# RESPONSE VALIDATION FIXTURES
# =============================================================================

@pytest.fixture
def expected_user_response_fields():
    """Expected fields in user response."""
    return ["id", "email", "username", "is_active"]


@pytest.fixture
def expected_login_response_fields():
    """Expected fields in login response."""
    return ["id", "email", "username", "is_active"]


# =============================================================================
# DATABASE SEEDING FIXTURES (Optional)
# =============================================================================

@pytest.fixture
def seed_test_data(db_session, user_auth_service):
    """Seed test database with initial data."""
    users = []
    
    # Create admin user
    admin_data = UserCreate(
        email="admin@example.com",
        username="admin",
        password="admin123",
        is_active=True
    )
    admin_user = user_auth_service.register_user(db_session, admin_data)
    users.append(admin_user)
    
    # Create regular users
    for i in range(5):
        user_data = UserCreate(
            email=f"seeded_user{i}@example.com",
            username=f"seeded_user{i}",
            password=f"password{i}",
            is_active=i % 2 == 0  # Alternate active/inactive
        )
        user = user_auth_service.register_user(db_session, user_data)
        users.append(user)
    
    return users


# =============================================================================
# PERFORMANCE TESTING FIXTURES
# =============================================================================

@pytest.fixture
def benchmark_data():
    """Data for performance/benchmark testing."""
    return {
        "user_creation_count": 100,
        "concurrent_requests": 10,
        "test_iterations": 50
    }
