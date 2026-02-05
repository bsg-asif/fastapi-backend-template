# FastAPI Backend Template - Testing Guide

This document explains how to use the testing framework set up in this FastAPI backend template.

## Overview

The testing setup includes:
- **`conftest.py`**: Comprehensive pytest fixtures for database, authentication, and API testing
- **`test_user_service.py`**: Unit tests for the UserAuthService
- **`test_api_endpoints.py`**: Integration tests for API endpoints

## Prerequisites

Make sure you have pytest and testing dependencies installed:

```bash
pip install pytest pytest-asyncio httpx
```

## Running Tests

### Run All Tests
```bash
pytest
```

### Run Specific Test Files
```bash
# Run only service tests
pytest tests/test_user_service.py

# Run only API tests  
pytest tests/test_api_endpoints.py
```

### Run Tests with Coverage
```bash
pytest --cov=app tests/
```

### Run Tests with Verbose Output
```bash
pytest -v
```

## Test Fixtures Reference

### Database Fixtures

- **`db_engine`**: Creates a test database engine
- **`db_session`**: Creates a clean database session for each test
- **`client`**: FastAPI test client with database override

### Service Fixtures

- **`user_auth_service`**: Instance of UserAuthService
- **`user_crud`**: Instance of User CRUD operations

### Test Data Fixtures

- **`sample_user_data`**: Basic user data dictionary
- **`sample_user_create`**: UserCreate schema instance
- **`sample_user_login`**: UserLogin schema instance  
- **`sample_user_update`**: UserUpdate schema instance
- **`created_user`**: User created in database
- **`authenticated_user_data`**: User with authentication token
- **`multiple_users`**: Multiple test users for pagination testing

### Authentication Fixtures

- **`mock_auth_middleware`**: Mock authentication middleware
- **`authenticated_client`**: Test client with authentication cookies

### API Endpoint Fixtures

- **`auth_endpoints`**: Authentication endpoint URLs
- **`user_endpoints`**: User management endpoint URLs
- **`health_check_endpoint`**: Health check endpoint URL

### Utility Fixtures

- **`password_hash_utility`**: Password hashing functions
- **`jwt_utility`**: JWT token functions
- **`mock_settings`**: Mock application settings

## Example Test Usage

### Testing User Service

```python
def test_register_user(db_session, user_auth_service, sample_user_create):
    """Test user registration."""
    user = user_auth_service.register_user(db_session, sample_user_create)
    
    assert user.email == sample_user_create.email
    assert user.id is not None
```

### Testing API Endpoints

```python
def test_login_api(client, created_user, sample_user_login, auth_endpoints):
    """Test login endpoint."""
    response = client.post(
        auth_endpoints["login"],
        json=sample_user_login.model_dump()
    )
    
    assert response.status_code == 200
    assert "access_token" in response.cookies
```

### Testing with Authentication

```python
def test_protected_endpoint(authenticated_client, user_endpoints):
    """Test protected endpoint with authentication."""
    response = authenticated_client.get(user_endpoints["list_users"])
    
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
```

## Test Categories

### Unit Tests (`test_user_service.py`)

Tests individual service functions in isolation:
- Password hashing and verification
- JWT token creation and validation
- User CRUD operations
- Authentication logic
- Error handling

### Integration Tests (`test_api_endpoints.py`)

Tests complete API workflows:
- User registration flow
- Login/logout flow
- Protected endpoint access
- Error responses
- Input validation

## Best Practices

### 1. Use Appropriate Fixtures
```python
# For service testing
def test_service_function(db_session, user_auth_service):
    pass

# For API testing  
def test_api_endpoint(client, auth_endpoints):
    pass

# For authenticated API testing
def test_protected_api(authenticated_client, user_endpoints):
    pass
```

### 2. Test Both Success and Failure Cases
```python
def test_login_success(client, created_user, sample_user_login, auth_endpoints):
    # Test successful login
    pass

def test_login_invalid_credentials(client, auth_endpoints):
    # Test login with wrong credentials
    pass
```

### 3. Use Descriptive Test Names
```python
def test_register_user_with_duplicate_email_should_fail():
    pass

def test_authenticated_user_can_update_own_profile():
    pass
```

### 4. Assert Multiple Aspects
```python
def test_user_registration(client, sample_user_data, auth_endpoints):
    response = client.post(auth_endpoints["register"], json=sample_user_data)
    
    # Assert status code
    assert response.status_code == 201
    
    # Assert response structure
    data = response.json()
    assert "id" in data
    assert "email" in data
    
    # Assert correct values
    assert data["email"] == sample_user_data["email"]
```

## Database Testing

The test setup uses a separate test database to avoid affecting development data:

1. **Isolated**: Each test gets a fresh database session
2. **Clean**: Database is created and dropped for each test
3. **Fast**: Uses in-memory SQLite by default for speed

## Authentication Testing

Two approaches for testing protected endpoints:

1. **Mock Authentication**: Use `mock_auth_middleware` to bypass authentication
2. **Real Authentication**: Use `authenticated_client` with real tokens

## Error Testing

Test error conditions using the provided fixtures:

```python
def test_invalid_data(client, invalid_user_data, auth_endpoints):
    for case_name, invalid_data in invalid_user_data.items():
        response = client.post(auth_endpoints["register"], json=invalid_data)
        assert response.status_code == 422  # Validation error
```

## Environment Setup

Make sure your test environment variables are set:

```bash
# .env.test
APP_ENV=test
SECRET_KEY=test-secret-key
SQLALCHEMY_DATABASE_URI=sqlite:///./test.db
```

## Extending the Test Suite

### Adding New Service Tests

1. Create test functions in `test_user_service.py`
2. Use existing fixtures or create new ones in `conftest.py`
3. Follow the naming convention: `test_[functionality]_[condition]`

### Adding New API Tests

1. Add test functions to `test_api_endpoints.py`
2. Create new endpoint fixtures in `conftest.py` if needed
3. Test both authenticated and unauthenticated scenarios

### Adding New Fixtures

Add new fixtures to `conftest.py`:

```python
@pytest.fixture
def custom_test_data():
    """Custom test data for specific tests."""
    return {"key": "value"}
```

## Troubleshooting

### Common Issues

1. **Database Connection Errors**: Check test database URL in settings
2. **Import Errors**: Ensure PYTHONPATH includes the project root
3. **Authentication Errors**: Verify JWT secret key is set for tests

### Debug Mode

Run tests in debug mode:
```bash
pytest -s --pdb
```

This comprehensive testing setup provides a solid foundation for testing your FastAPI application with proper isolation, authentication, and coverage of both success and error scenarios.