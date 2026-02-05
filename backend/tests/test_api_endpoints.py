from fastapi import status


class TestAuthAPI:
    """Test cases for authentication endpoints."""

    def test_register_user_success(self, client, sample_user_data, auth_endpoints):
        """Test successful user registration."""
        response = client.post(auth_endpoints["register"], json=sample_user_data)
        
        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        assert data["email"] == sample_user_data["email"]
        assert data["username"] == sample_user_data["username"]
        assert data["is_active"] == sample_user_data["is_active"]
        assert "id" in data

    def test_register_user_invalid_email(self, client, auth_endpoints):
        """Test user registration with invalid email."""
        invalid_data = {
            "email": "invalid-email",
            "username": "testuser",
            "password": "password123"
        }
        
        response = client.post(auth_endpoints["register"], json=invalid_data)
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    def test_register_user_missing_fields(self, client, auth_endpoints):
        """Test user registration with missing required fields."""
        incomplete_data = {
            "email": "test@example.com"
            # Missing username and password
        }
        
        response = client.post(auth_endpoints["register"], json=incomplete_data)
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    def test_register_duplicate_user(self, client, created_user, auth_endpoints):
        """Test registration with duplicate email/username."""
        duplicate_data = {
            "email": created_user.email,
            "username": "different_user",
            "password": "password123"
        }
        
        response = client.post(auth_endpoints["register"], json=duplicate_data)
        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_login_success(self, client, created_user, sample_user_login, auth_endpoints):
        """Test successful user login."""
        response = client.post(
            auth_endpoints["login"],
            json=sample_user_login.model_dump()
        )
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["email"] == created_user.email
        assert data["username"] == created_user.username
        
        # Check if access token cookie is set
        assert "access_token" in response.cookies

    def test_login_wrong_password(self, client, created_user, auth_endpoints):
        """Test login with wrong password."""
        login_data = {
            "email": created_user.email,
            "password": "wrongpassword"
        }
        
        response = client.post(auth_endpoints["login"], json=login_data)
        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_login_nonexistent_user(self, client, auth_endpoints):
        """Test login with non-existent user."""
        login_data = {
            "email": "nonexistent@example.com",
            "password": "password123"
        }
        
        response = client.post(auth_endpoints["login"], json=login_data)
        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_logout(self, authenticated_client, auth_endpoints):
        """Test user logout."""
        response = authenticated_client.post(auth_endpoints["logout"])
        
        assert response.status_code == status.HTTP_204_NO_CONTENT
        # Check if access token cookie is cleared
        assert response.cookies.get("access_token", "") == ""

    def test_get_current_user(self, authenticated_client, authenticated_user_data, auth_endpoints):
        """Test getting current user info."""
        response = authenticated_client.get(auth_endpoints["me"])
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        user = authenticated_user_data["user"]
        assert data["id"] == user.id
        assert data["email"] == user.email
        assert data["username"] == user.username

    def test_get_current_user_unauthenticated(self, client, auth_endpoints):
        """Test getting current user without authentication."""
        response = client.get(auth_endpoints["me"])
        assert response.status_code == status.HTTP_401_UNAUTHORIZED


class TestUserAPI:
    """Test cases for user management endpoints."""

    def test_list_users_authenticated(self, authenticated_client, multiple_users, user_endpoints):
        """Test listing users with authentication."""
        response = authenticated_client.get(user_endpoints["list_users"])
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= len(multiple_users)

    def test_list_users_unauthenticated(self, client, user_endpoints):
        """Test listing users without authentication."""
        response = client.get(user_endpoints["list_users"])
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_list_users_with_pagination(self, authenticated_client, multiple_users, user_endpoints):
        """Test user listing with pagination parameters."""
        response = authenticated_client.get(f"{user_endpoints['list_users']}?skip=0&limit=2")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert len(data) <= 2

    def test_create_user_authenticated(self, authenticated_client, user_endpoints):
        """Test creating user with authentication."""
        new_user_data = {
            "email": "newuser@example.com",
            "username": "newuser",
            "password": "password123",
            "is_active": True
        }
        
        response = authenticated_client.post(user_endpoints["create_user"], json=new_user_data)
        
        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        assert data["email"] == new_user_data["email"]
        assert data["username"] == new_user_data["username"]

    def test_get_user_by_id(self, authenticated_client, created_user, user_endpoints):
        """Test getting user by ID."""
        endpoint = user_endpoints["get_user"].format(user_id=created_user.id)
        response = authenticated_client.get(endpoint)
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["id"] == created_user.id
        assert data["email"] == created_user.email

    def test_get_user_not_found(self, authenticated_client, user_endpoints):
        """Test getting non-existent user."""
        endpoint = user_endpoints["get_user"].format(user_id=99999)
        response = authenticated_client.get(endpoint)
        
        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_update_own_user(self, authenticated_client, authenticated_user_data, user_endpoints):
        """Test updating own user profile."""
        user = authenticated_user_data["user"]
        update_data = {
            "email": "updated@example.com",
            "username": "updateduser"
        }
        
        endpoint = user_endpoints["update_user"].format(user_id=user.id)
        response = authenticated_client.put(endpoint, json=update_data)
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["email"] == update_data["email"]
        assert data["username"] == update_data["username"]

    def test_update_other_user_forbidden(self, authenticated_client, created_user, user_endpoints):
        """Test updating another user's profile (should be forbidden)."""
        update_data = {
            "email": "hacker@example.com",
            "username": "hacker"
        }
        
        # Try to update a different user (not the authenticated one)
        endpoint = user_endpoints["update_user"].format(user_id=created_user.id + 1000)
        response = authenticated_client.put(endpoint, json=update_data)
        
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_delete_own_user(self, authenticated_client, authenticated_user_data, user_endpoints):
        """Test deleting own user account."""
        user = authenticated_user_data["user"]
        endpoint = user_endpoints["delete_user"].format(user_id=user.id)
        
        response = authenticated_client.delete(endpoint)
        assert response.status_code == status.HTTP_204_NO_CONTENT

    def test_delete_other_user_forbidden(self, authenticated_client, created_user, user_endpoints):
        """Test deleting another user's account (should be forbidden)."""
        endpoint = user_endpoints["delete_user"].format(user_id=created_user.id + 1000)
        response = authenticated_client.delete(endpoint)
        
        assert response.status_code == status.HTTP_403_FORBIDDEN


class TestHealthCheck:
    """Test cases for health check endpoint."""

    def test_health_check(self, client, health_check_endpoint):
        """Test health check endpoint."""
        response = client.get(health_check_endpoint)
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["status"] == "ok"


class TestErrorHandling:
    """Test cases for error handling and edge cases."""

    def test_invalid_json_payload(self, client, auth_endpoints):
        """Test API with invalid JSON payload."""
        response = client.post(
            auth_endpoints["register"],
            data="invalid json",
            headers={"Content-Type": "application/json"}
        )
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    def test_missing_content_type(self, client, auth_endpoints):
        """Test API without proper content type."""
        response = client.post(
            auth_endpoints["register"],
            data='{"email": "test@example.com"}'
        )
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    def test_empty_request_body(self, client, auth_endpoints):
        """Test API with empty request body."""
        response = client.post(auth_endpoints["register"], json={})
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


class TestInputValidation:
    """Test cases for input validation."""

    def test_email_validation_formats(self, client, auth_endpoints):
        """Test various email format validations."""
        invalid_emails = [
            "plainaddress",
            "@missingdomain.com",
            "missing@.com",
            "missing.domain@.com",
            "spaces in@email.com",
            "email@domain",
            "email@-domain.com"
        ]
        
        for invalid_email in invalid_emails:
            user_data = {
                "email": invalid_email,
                "username": "testuser",
                "password": "password123"
            }
            
            response = client.post(auth_endpoints["register"], json=user_data)
            assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    def test_password_requirements(self, client, auth_endpoints):
        """Test password validation requirements."""
        user_data = {
            "email": "test@example.com",
            "username": "testuser",
            "password": ""  # Empty password
        }
        
        response = client.post(auth_endpoints["register"], json=user_data)
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    def test_username_validation(self, client, auth_endpoints):
        """Test username validation."""
        user_data = {
            "email": "test@example.com",
            "username": "",  # Empty username
            "password": "password123"
        }
        
        response = client.post(auth_endpoints["register"], json=user_data)
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY