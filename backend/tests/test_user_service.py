import pytest

from app.schemas.user import UserCreate, UserUpdate
from app.utils.exceptions import InvalidUserException


class TestUserAuthService:
    """Test cases for UserAuthService."""

    def test_hash_password(self, user_auth_service):
        """Test password hashing."""
        password = "testpassword123"
        hashed = user_auth_service.hash_password(password)
        
        assert hashed != password
        assert isinstance(hashed, str)
        assert len(hashed) > 0

    def test_verify_password(self, user_auth_service):
        """Test password verification."""
        password = "testpassword123"
        hashed = user_auth_service.hash_password(password)
        
        assert user_auth_service.verify_password(password, hashed) is True
        assert user_auth_service.verify_password("wrongpassword", hashed) is False

    def test_create_access_token(self, user_auth_service):
        """Test JWT token creation."""
        data = {"sub": "test@example.com", "user_id": 1}
        token = user_auth_service.create_access_token(data)
        
        assert isinstance(token, str)
        assert len(token) > 0

    def test_verify_token(self, user_auth_service):
        """Test JWT token verification."""
        data = {"sub": "test@example.com", "user_id": 1}
        token = user_auth_service.create_access_token(data)
        
        decoded = user_auth_service.verify_token(token)
        assert decoded["sub"] == "test@example.com"
        assert decoded["user_id"] == 1

    def test_verify_invalid_token(self, user_auth_service):
        """Test verification of invalid JWT token."""
        with pytest.raises(InvalidUserException):
            user_auth_service.verify_token("invalid_token")

    def test_register_user_success(self, db_session, user_auth_service, sample_user_create):
        """Test successful user registration."""
        user = user_auth_service.register_user(db_session, sample_user_create)
        
        assert user.email == sample_user_create.email
        assert user.username == sample_user_create.username
        assert user.is_active == sample_user_create.is_active
        assert user.id is not None

    def test_register_duplicate_email(self, db_session, user_auth_service, sample_user_create):
        """Test registration with duplicate email."""
        # Register first user
        user_auth_service.register_user(db_session, sample_user_create)
        
        # Try to register with same email
        duplicate_user = UserCreate(
            email=sample_user_create.email,
            username="different_username",
            password="password123"
        )
        
        with pytest.raises(InvalidUserException):
            user_auth_service.register_user(db_session, duplicate_user)

    def test_register_duplicate_username(self, db_session, user_auth_service, sample_user_create):
        """Test registration with duplicate username."""
        # Register first user
        user_auth_service.register_user(db_session, sample_user_create)
        
        # Try to register with same username
        duplicate_user = UserCreate(
            email="different@example.com",
            username=sample_user_create.username,
            password="password123"
        )
        
        with pytest.raises(InvalidUserException):
            user_auth_service.register_user(db_session, duplicate_user)

    def test_authenticate_user_success(self, db_session, user_auth_service, created_user, sample_user_login):
        """Test successful user authentication."""
        authenticated_user = user_auth_service.authenticate_user(
            db_session, 
            sample_user_login.email, 
            sample_user_login.password
        )
        
        assert authenticated_user.id == created_user.id
        assert authenticated_user.email == created_user.email

    def test_authenticate_user_wrong_email(self, db_session, user_auth_service):
        """Test authentication with wrong email."""
        with pytest.raises(InvalidUserException):
            user_auth_service.authenticate_user(db_session, "wrong@example.com", "password")

    def test_authenticate_user_wrong_password(self, db_session, user_auth_service, created_user):
        """Test authentication with wrong password."""
        with pytest.raises(InvalidUserException):
            user_auth_service.authenticate_user(db_session, created_user.email, "wrongpassword")

    def test_login_success(self, db_session, user_auth_service, created_user, sample_user_login):
        """Test successful login."""
        result = user_auth_service.login(db_session, sample_user_login)
        
        assert "access_token" in result
        assert "token_type" in result
        assert "user" in result
        assert result["token_type"] == "bearer"
        assert result["user"]["email"] == created_user.email

    def test_get_current_user_success(self, db_session, user_auth_service, authenticated_user_data):
        """Test getting current user with valid token."""
        user = user_auth_service.get_current_user(
            db_session, 
            authenticated_user_data["access_token"]
        )
        
        assert user.id == authenticated_user_data["user"].id
        assert user.email == authenticated_user_data["user"].email

    def test_get_current_user_invalid_token(self, db_session, user_auth_service):
        """Test getting current user with invalid token."""
        with pytest.raises(InvalidUserException):
            user_auth_service.get_current_user(db_session, "invalid_token")

    def test_get_user_by_email(self, db_session, user_auth_service, created_user):
        """Test getting user by email."""
        user = user_auth_service.get_user_by_email(db_session, created_user.email)
        
        assert user is not None
        assert user.id == created_user.id
        assert user.email == created_user.email

    def test_get_user_by_username(self, db_session, user_auth_service, created_user):
        """Test getting user by username."""
        user = user_auth_service.get_user_by_username(db_session, created_user.username)
        
        assert user is not None
        assert user.id == created_user.id
        assert user.username == created_user.username

    def test_get_user_by_id(self, db_session, user_auth_service, created_user):
        """Test getting user by ID."""
        user = user_auth_service.get_user_by_id(db_session, created_user.id)
        
        assert user is not None
        assert user.id == created_user.id

    def test_list_users(self, db_session, user_auth_service, multiple_users):
        """Test listing users with pagination."""
        users = user_auth_service.list_users(db_session, skip=0, limit=100)
        
        assert len(users) == len(multiple_users)
        assert all(user.id is not None for user in users)

    def test_list_users_pagination(self, db_session, user_auth_service, multiple_users):
        """Test user listing pagination."""
        # Get first page
        page1 = user_auth_service.list_users(db_session, skip=0, limit=2)
        # Get second page
        page2 = user_auth_service.list_users(db_session, skip=2, limit=2)
        
        assert len(page1) == 2
        assert len(page2) <= 2
        assert page1[0].id != page2[0].id if len(page2) > 0 else True

    def test_update_user_success(self, db_session, user_auth_service, created_user):
        """Test successful user update."""
        update_data = UserUpdate(
            email="updated@example.com",
            username="updated_username"
        )
        
        updated_user = user_auth_service.update_user(db_session, created_user.id, update_data)
        
        assert updated_user.email == "updated@example.com"
        assert updated_user.username == "updated_username"
        assert updated_user.id == created_user.id

    def test_update_user_not_found(self, db_session, user_auth_service):
        """Test updating non-existent user."""
        update_data = UserUpdate(email="new@example.com")
        
        with pytest.raises(InvalidUserException):
            user_auth_service.update_user(db_session, 99999, update_data)

    def test_delete_user_success(self, db_session, user_auth_service, created_user):
        """Test successful user deletion."""
        user_auth_service.delete_user(db_session, created_user.id)
        
        # Verify user is deleted
        deleted_user = user_auth_service.get_user_by_id(db_session, created_user.id)
        assert deleted_user is None

    def test_delete_user_not_found(self, db_session, user_auth_service):
        """Test deleting non-existent user."""
        with pytest.raises(InvalidUserException):
            user_auth_service.delete_user(db_session, 99999)

    def test_change_password_success(self, db_session, user_auth_service, created_user):
        """Test successful password change."""
        old_password = "testpassword123"
        new_password = "newpassword456"
        
        user_auth_service.change_password(db_session, created_user.id, old_password, new_password)
        
        # Verify new password works
        updated_user = user_auth_service.get_user_by_id(db_session, created_user.id)
        assert user_auth_service.verify_password(new_password, updated_user.hashed_password)

    def test_change_password_wrong_old_password(self, db_session, user_auth_service, created_user):
        """Test password change with wrong old password."""
        with pytest.raises(InvalidUserException):
            user_auth_service.change_password(db_session, created_user.id, "wrongpassword", "newpassword")

    def test_reset_password_success(self, db_session, user_auth_service, created_user):
        """Test successful password reset."""
        new_password = "resetpassword123"
        
        user_auth_service.reset_password(db_session, created_user.email, new_password)
        
        # Verify new password works
        updated_user = user_auth_service.get_user_by_id(db_session, created_user.id)
        assert user_auth_service.verify_password(new_password, updated_user.hashed_password)

    def test_reset_password_email_not_found(self, db_session, user_auth_service):
        """Test password reset with non-existent email."""
        with pytest.raises(InvalidUserException):
            user_auth_service.reset_password(db_session, "nonexistent@example.com", "newpassword")