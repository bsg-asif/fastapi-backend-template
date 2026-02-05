# Design Patterns & Architecture Guide 🏗️

## Overview

This FastAPI template implements a sophisticated architectural pattern that combines the **Builder Factory Pattern** with several other design patterns to create a scalable, maintainable, and testable backend application. This document outlines the design patterns used and explains how they work together to form a cohesive architecture.

## 🏛️ Architectural Patterns

### 1. Builder Factory Pattern

The **Builder Factory Pattern** is the core architectural pattern used throughout this template. It combines aspects of both the Builder and Factory patterns to create flexible, reusable components.

#### Implementation in Our Template

**Generic CRUD Factory (Builder Pattern)**
```python
# app/db/crud.py
class CRUDBase(Generic[ModelType, CreateSchemaType, UpdateSchemaType]):
    def __init__(self, *, model: Type[ModelType]):
        self.model = model
    
    def get(self, db: Session, id: str) -> Optional[ModelType]:
        return db.get(self.model, id)
    
    def create(self, db: Session, *, obj_in: CreateSchemaType) -> ModelType:
        # Builder pattern - step by step object construction
        obj_in_data = jsonable_encoder(obj_in)
        db_obj = self.model(**obj_in_data)
        db_obj.updated_at = datetime.now()
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj
```

**Factory Usage in Services**
```python
# app/services/user.py
user_crud = CRUDBase(model=User)  # Factory creates specialized CRUD for User

class UserAuthService:
    def register_user(self, db: Session, user_in: UserCreate) -> User:
        # Using the factory-built CRUD operations
        user = User(
            email=user_in.email,
            username=user_in.username,
            hashed_password=self.hash_password(user_in.password),
            is_active=user_in.is_active,
        )
        user = user_crud.create(db, obj_in=user)  # Factory method
        return user
```

#### Benefits of Builder Factory Pattern

1. **Type Safety**: Generic typing ensures compile-time type checking
2. **Reusability**: Same CRUD factory works for any model
3. **Consistency**: All database operations follow the same pattern
4. **Extensibility**: Easy to add new operations or customize existing ones
5. **Testability**: Mock factories easily for testing

### 2. Layered Architecture Pattern

The template follows a strict layered architecture with clear separation of concerns:

```
┌─────────────────────────┐
│   API Layer (Routes)    │  ← HTTP requests, response formatting
├─────────────────────────┤
│   Service Layer         │  ← Business logic, orchestration
├─────────────────────────┤
│   Repository Layer      │  ← Data access, CRUD operations
├─────────────────────────┤
│   Model Layer          │  ← Database entities, schemas
└─────────────────────────┘
```

**Implementation Example**:

```python
# API Layer - app/api/user.py
@router.post("/register", response_model=UserRead)
def register_user(payload: UserCreate, db: Session = Depends(get_db)) -> UserRead:
    user = user_service.register_user(db, payload)  # Delegates to service
    return UserRead.model_validate(user)

# Service Layer - app/services/user.py
class UserAuthService:
    def register_user(self, db: Session, user_in: UserCreate) -> User:
        # Business logic validation
        if self.get_user_by_email(db, user_in.email):
            raise InvalidUserException("User already exists")
        
        # Delegates to repository layer
        user = user_crud.create(db, obj_in=user)
        return user

# Repository Layer - app/db/crud.py
class CRUDBase:
    def create(self, db: Session, *, obj_in: CreateSchemaType) -> ModelType:
        # Database operations only
        obj_in_data = jsonable_encoder(obj_in)
        db_obj = self.model(**obj_in_data)
        db.add(db_obj)
        db.commit()
        return db_obj
```

### 3. Dependency Injection Pattern

FastAPI's dependency injection system is extensively used for:

#### Database Session Management
```python
# app/db/session.py
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Usage in API
@router.get("/users/")
def list_users(db: Session = Depends(get_db)):  # Injected dependency
    return user_service.list_users(db)
```

#### Authentication Dependencies
```python
# app/api/user.py
def get_current_user(request: Request, db: Session = Depends(get_db)) -> UserRead:
    token = request.cookies.get("access_token")
    user = user_service.get_current_user(db, token)
    return UserRead.model_validate(user)

CurrentUser = Annotated[UserRead, Depends(get_current_user)]

@router.get("/me")
def read_current_user(current_user: CurrentUser) -> UserRead:  # Injected user
    return current_user
```

### 4. Repository Pattern

The CRUD base class implements the Repository pattern, abstracting data access:

```python
class CRUDBase(Generic[ModelType, CreateSchemaType, UpdateSchemaType]):
    """Repository pattern implementation for database operations"""
    
    def get_by_field(self, db: Session, field: str, value: Any) -> Optional[ModelType]:
        return db.query(self.model).filter(getattr(self.model, field) == value).first()
    
    def get_multi(self, db: Session, *, skip: int = 0, limit: int = 100) -> List[ModelType]:
        return db.query(self.model).offset(skip).limit(limit).all()
```

### 5. Service Layer Pattern

Business logic is encapsulated in service classes:

```python
class UserAuthService:
    """Service layer encapsulating user authentication business logic"""
    
    def __init__(self) -> None:
        self.secret_key = settings.SECRET_KEY
        self.algorithm = "HS256"
        self.access_token_expire_minutes = 30
    
    def register_user(self, db: Session, user_in: UserCreate) -> User:
        # Business rules and validation
        if self.get_user_by_email(db, user_in.email):
            raise InvalidUserException("User already exists")
        
        # Coordinate multiple operations
        hashed_password = self.hash_password(user_in.password)
        user = User(email=user_in.email, hashed_password=hashed_password)
        return user_crud.create(db, obj_in=user)
```

## 🧱 Design Pattern Benefits

### 1. Builder Factory Pattern Benefits

#### **Flexible Object Construction**
```python
# Different CRUD builders for different models
user_crud = CRUDBase(model=User)
product_crud = CRUDBase(model=Product)
order_crud = CRUDBase(model=Order)

# All have the same interface but work with different types
user = user_crud.create(db, obj_in=user_data)
product = product_crud.create(db, obj_in=product_data)
```

#### **Type-Safe Generic Implementation**
```python
# Compile-time type checking ensures correctness
ModelType = TypeVar("ModelType", bound=Base)
CreateSchemaType = TypeVar("CreateSchemaType", bound=BaseModel)

class CRUDBase(Generic[ModelType, CreateSchemaType, UpdateSchemaType]):
    # Type safety throughout the class
```

#### **Consistent API Across Models**
```python
# Every model gets the same CRUD operations
class UserService:
    def __init__(self):
        self.crud = CRUDBase(model=User)  # Factory creates User CRUD
    
class ProductService:
    def __init__(self):
        self.crud = CRUDBase(model=Product)  # Factory creates Product CRUD
```

### 2. Separation of Concerns

Each layer has a single responsibility:

- **API Layer**: HTTP handling, request/response serialization
- **Service Layer**: Business logic, validation, orchestration
- **Repository Layer**: Data access, database operations
- **Model Layer**: Data structure, relationships

### 3. Testability

Patterns enable comprehensive testing:

```python
# Mock the repository layer
@pytest.fixture
def mock_user_crud(monkeypatch):
    mock_crud = Mock()
    monkeypatch.setattr("app.services.user.user_crud", mock_crud)
    return mock_crud

# Test service logic independently
def test_register_user_duplicate_email(mock_user_crud):
    mock_user_crud.get_by_field.return_value = existing_user
    service = UserAuthService()
    
    with pytest.raises(InvalidUserException):
        service.register_user(db, duplicate_user_data)
```

## 🔧 Implementation Patterns

### 1. Configuration Factory Pattern

Settings are constructed using a factory approach:

```python
# core/config.py
class Settings(BaseSettings):
    model_config = ConfigDict(case_sensitive=True)
    
    PROJECT_NAME: str = "Template FastAPI Backend"
    APP_ENV: str = os.environ['APP_ENV']
    SECRET_KEY: str = os.environ['SECRET_KEY']

settings = Settings()  # Factory creates configured settings instance
```

### 2. Middleware Factory Pattern

Middleware is built using factory functions:

```python
# app/middlewares/auth.py
class AuthMiddleware:
    def __init__(self, app, open_endpoints: List[str] = None):
        self.open_endpoints = open_endpoints or []
        # Build middleware configuration
        self.api_schema = get_openapi(
            title=constants.API_DOC_TITLE,
            version=constants.API_VERSION,
            routes=app.routes
        )

# Factory usage in main.py
auth_middleware = AuthMiddleware(app=app)  # Factory creates configured middleware
app.middleware('http')(auth_middleware)
```

### 3. Schema Factory Pattern

Pydantic schemas act as factories for data validation:

```python
# app/schemas/user.py
class UserCreate(UserBase):
    password: str

class UserUpdate(BaseModel):
    email: Optional[EmailStr] = None
    username: Optional[str] = None

# Factory usage - creates validated objects
user_data = UserCreate(email="test@example.com", username="test", password="pass")
update_data = UserUpdate(email="new@example.com")
```

### 4. Exception Factory Pattern

Custom exceptions are built using a factory approach:

```python
# app/utils/exceptions.py
class CustomException(Exception):
    def __init__(self, error_type):
        self.error_type = error_type

class InvalidUserException(CustomException):
    pass

# Factory usage
raise InvalidUserException("User not found")  # Factory creates specific exception
```

## 🚀 Extending with Patterns

### Adding New Models Following the Pattern

1. **Create the Model** (Model Layer)
```python
# app/models/product.py
class Product(Base, Timestamp):
    __tablename__ = 'products'
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    price = Column(Float, nullable=False)
```

2. **Create Schemas** (Schema Factory)
```python
# app/schemas/product.py
class ProductBase(BaseModel):
    name: str
    price: float

class ProductCreate(ProductBase):
    pass

class ProductRead(ProductBase):
    id: int
    
    class Config:
        from_attributes = True
```

3. **Create Service** (Service Layer + Repository Pattern)
```python
# app/services/product.py
from app.db.crud import CRUDBase
from app.models.product import Product

product_crud = CRUDBase(model=Product)  # Factory creates Product CRUD

class ProductService:
    def __init__(self):
        self.crud = product_crud
    
    def create_product(self, db: Session, product_in: ProductCreate) -> Product:
        # Business logic here
        return self.crud.create(db, obj_in=product_in)
```

4. **Create API Routes** (API Layer)
```python
# app/api/product.py
from app.services.product import ProductService

product_service = ProductService()  # Factory creates service instance

@router.post("/", response_model=ProductRead)
def create_product(
    payload: ProductCreate,
    db: Session = Depends(get_db)
) -> ProductRead:
    product = product_service.create_product(db, payload)
    return ProductRead.model_validate(product)
```

### Testing New Components

The patterns ensure consistent testing approaches:

```python
# tests/test_product_service.py
@pytest.fixture
def product_service():
    return ProductService()  # Factory creates service for testing

@pytest.fixture
def sample_product_data():
    return ProductCreate(name="Test Product", price=99.99)

def test_create_product(db_session, product_service, sample_product_data):
    product = product_service.create_product(db_session, sample_product_data)
    assert product.name == sample_product_data.name
    assert product.price == sample_product_data.price
```

## 🎯 Pattern Benefits Summary

### 1. **Maintainability**
- Clear separation of concerns
- Consistent patterns across the codebase
- Easy to locate and modify functionality

### 2. **Scalability**
- Generic factories work with any model
- New features follow established patterns
- Minimal code duplication

### 3. **Testability**
- Each layer can be tested independently
- Mock factories for isolated testing
- Consistent test patterns

### 4. **Type Safety**
- Generic typing provides compile-time checks
- IDE support with autocomplete
- Reduced runtime errors

### 5. **Flexibility**
- Easy to swap implementations
- Configuration-driven behavior
- Extensible without modification

## 📚 Pattern References

### Builder Factory Pattern Components

1. **Generic Base Classes**: `CRUDBase`, `Base`, `Timestamp`
2. **Factory Functions**: Service constructors, middleware builders
3. **Builder Methods**: Step-by-step object construction in CRUD operations
4. **Product Classes**: Specific implementations (UserAuthService, etc.)

### Supporting Patterns

1. **Dependency Injection**: FastAPI's `Depends()` system
2. **Repository Pattern**: `CRUDBase` abstraction
3. **Service Layer**: Business logic encapsulation
4. **Factory Method**: Settings, middleware, service creation
5. **Template Method**: Base class methods with customizable steps

## 🔄 Pattern Interactions

The patterns work together harmoniously:

```mermaid
graph TD
    A[API Layer] --> B[Service Layer]
    B --> C[Repository Layer]
    C --> D[Model Layer]
    
    E[Factory Pattern] --> B
    E --> C
    
    F[Dependency Injection] --> A
    F --> B
    F --> C
    
    G[Builder Pattern] --> C
    G --> D
```

This architectural approach ensures that your FastAPI application is:
- **Maintainable**: Clear patterns and separation
- **Scalable**: Easy to extend and modify
- **Testable**: Each component can be tested in isolation
- **Type-Safe**: Compile-time guarantees
- **Consistent**: Same patterns throughout the codebase

By following these patterns, developers can quickly understand the codebase structure and add new features with confidence, knowing they're following established, proven architectural principles.