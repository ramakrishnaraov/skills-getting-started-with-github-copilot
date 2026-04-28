"""
Tests for POST /activities/{activity_name}/signup endpoint.
Comprehensive tests for student registration with validation, business logic, and edge cases.
Uses AAA (Arrange-Act-Assert) pattern for test structure.
"""

import pytest


class TestSignupHappyPath:
    """Happy path tests for activity signup."""
    
    def test_valid_signup_to_activity(self, client):
        """
        AAA Test: Valid student signup to an activity succeeds.
        
        Arrange: Prepare valid registration data
        Act: POST valid registration to Chess Club
        Assert: Status 200, participant added to activity
        """
        # Arrange
        activity_name = "Chess Club"
        registration_data = {
            "student_name": "Alice Johnson",
            "email": "alice@example.com",
            "grade_level": "10",
            "goals": "Learn advanced strategies",
            "guardian_consent": True
        }
        
        # Act
        response = client.post(
            f"/activities/{activity_name}/signup",
            json=registration_data
        )
        
        # Assert
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "registration" in data
        assert data["registration"]["student_name"] == "Alice Johnson"
        assert data["registration"]["activity"] == activity_name
        assert "9 spots remaining" in data["message"]  # 12 - 2 (initial) - 1 (new) = 9
        
        # Verify participant was added
        activities_response = client.get("/activities")
        activities = activities_response.json()
        chess_club = activities["Chess Club"]
        assert chess_club["participant_count"] == 3
        assert "alice@example.com" in chess_club["participants"]
    
    def test_signup_without_optional_goals(self, client):
        """
        AAA Test: Signup works without optional goals field.
        
        Arrange: Registration data without goals (optional field)
        Act: POST to activity without goals
        Assert: Status 200, registration succeeds with empty goals
        """
        # Arrange
        activity_name = "Robotics Club"
        registration_data = {
            "student_name": "Bob Smith",
            "email": "bob@example.com",
            "grade_level": "11",
            "guardian_consent": True
            # goals field omitted
        }
        
        # Act
        response = client.post(
            f"/activities/{activity_name}/signup",
            json=registration_data
        )
        
        # Assert
        assert response.status_code == 200
        data = response.json()
        assert data["registration"]["goals"] == ""
    
    def test_multiple_signups_same_activity(self, client):
        """
        AAA Test: Multiple different students can signup to same activity.
        
        Arrange: Two different valid registration datasets
        Act: POST first signup, then second signup to same activity
        Assert: Both status 200, both participants added
        """
        # Arrange
        activity_name = "Programming Class"
        student1 = {
            "student_name": "Carol White",
            "email": "carol@example.com",
            "grade_level": "9",
            "guardian_consent": True
        }
        student2 = {
            "student_name": "David Brown",
            "email": "david@example.com",
            "grade_level": "12",
            "guardian_consent": True
        }
        
        # Act
        response1 = client.post(f"/activities/{activity_name}/signup", json=student1)
        response2 = client.post(f"/activities/{activity_name}/signup", json=student2)
        
        # Assert
        assert response1.status_code == 200
        assert response2.status_code == 200
        
        activities = client.get("/activities").json()
        prog_class = activities["Programming Class"]
        assert prog_class["participant_count"] == 4  # 2 initial + 2 new
        assert "carol@example.com" in prog_class["participants"]
        assert "david@example.com" in prog_class["participants"]


class TestSignupValidationErrors:
    """Test validation error cases for signup."""
    
    def test_invalid_email_format(self, client):
        """
        AAA Test: Signup fails with invalid email format.
        
        Arrange: Registration with malformed email
        Act: POST with invalid email
        Assert: Status 422 (validation error)
        """
        # Arrange
        activity_name = "Drama Club"  # Will 404, but validation happens first
        registration_data = {
            "student_name": "Emma Davis",
            "email": "not-an-email",
            "grade_level": "10",
            "guardian_consent": True
        }
        
        # Act
        response = client.post(
            f"/activities/{activity_name}/signup",
            json=registration_data
        )
        
        # Assert
        assert response.status_code == 422
    
    def test_missing_student_name_field(self, client):
        """
        AAA Test: Signup fails when student_name is missing.
        
        Arrange: Registration without student_name
        Act: POST without required field
        Assert: Status 422 (validation error)
        """
        # Arrange
        activity_name = "Chess Club"
        registration_data = {
            # student_name missing
            "email": "test@example.com",
            "grade_level": "10",
            "guardian_consent": True
        }
        
        # Act
        response = client.post(
            f"/activities/{activity_name}/signup",
            json=registration_data
        )
        
        # Assert
        assert response.status_code == 422
    
    def test_missing_email_field(self, client):
        """
        AAA Test: Signup fails when email is missing.
        
        Arrange: Registration without email
        Act: POST without required field
        Assert: Status 422 (validation error)
        """
        # Arrange
        activity_name = "Chess Club"
        registration_data = {
            "student_name": "Test Student",
            # email missing
            "grade_level": "10",
            "guardian_consent": True
        }
        
        # Act
        response = client.post(
            f"/activities/{activity_name}/signup",
            json=registration_data
        )
        
        # Assert
        assert response.status_code == 422
    
    def test_missing_grade_level_field(self, client):
        """
        AAA Test: Signup fails when grade_level is missing.
        
        Arrange: Registration without grade_level
        Act: POST without required field
        Assert: Status 422 (validation error)
        """
        # Arrange
        activity_name = "Chess Club"
        registration_data = {
            "student_name": "Test Student",
            "email": "test@example.com",
            # grade_level missing
            "guardian_consent": True
        }
        
        # Act
        response = client.post(
            f"/activities/{activity_name}/signup",
            json=registration_data
        )
        
        # Assert
        assert response.status_code == 422
    
    def test_missing_guardian_consent_field(self, client):
        """
        AAA Test: Signup fails when guardian_consent is missing.
        
        Arrange: Registration without guardian_consent
        Act: POST without required field
        Assert: Status 422 (validation error)
        """
        # Arrange
        activity_name = "Chess Club"
        registration_data = {
            "student_name": "Test Student",
            "email": "test@example.com",
            "grade_level": "10"
            # guardian_consent missing
        }
        
        # Act
        response = client.post(
            f"/activities/{activity_name}/signup",
            json=registration_data
        )
        
        # Assert
        assert response.status_code == 422
    
    def test_student_name_too_short(self, client):
        """
        AAA Test: Signup fails when student_name is too short (< 2 chars).
        
        Arrange: Registration with 1-character name
        Act: POST with single char name
        Assert: Status 422 (validation error)
        """
        # Arrange
        activity_name = "Chess Club"
        registration_data = {
            "student_name": "A",
            "email": "test@example.com",
            "grade_level": "10",
            "guardian_consent": True
        }
        
        # Act
        response = client.post(
            f"/activities/{activity_name}/signup",
            json=registration_data
        )
        
        # Assert
        assert response.status_code == 422
    
    def test_student_name_too_long(self, client):
        """
        AAA Test: Signup fails when student_name exceeds max length (> 80 chars).
        
        Arrange: Registration with 81-character name
        Act: POST with overly long name
        Assert: Status 422 (validation error)
        """
        # Arrange
        activity_name = "Chess Club"
        long_name = "A" * 81
        registration_data = {
            "student_name": long_name,
            "email": "test@example.com",
            "grade_level": "10",
            "guardian_consent": True
        }
        
        # Act
        response = client.post(
            f"/activities/{activity_name}/signup",
            json=registration_data
        )
        
        # Assert
        assert response.status_code == 422
    
    def test_goals_exceeds_max_length(self, client):
        """
        AAA Test: Signup fails when goals field exceeds max length (> 300 chars).
        
        Arrange: Registration with 301-character goals
        Act: POST with overly long goals
        Assert: Status 422 (validation error)
        """
        # Arrange
        activity_name = "Chess Club"
        registration_data = {
            "student_name": "Test Student",
            "email": "test@example.com",
            "grade_level": "10",
            "goals": "A" * 301,
            "guardian_consent": True
        }
        
        # Act
        response = client.post(
            f"/activities/{activity_name}/signup",
            json=registration_data
        )
        
        # Assert
        assert response.status_code == 422


class TestSignupBusinessLogic:
    """Test business logic and edge cases for signup."""
    
    def test_guardian_consent_required_false_rejected(self, client):
        """
        AAA Test: Signup fails when guardian_consent is false.
        
        Arrange: Valid registration but guardian_consent=false
        Act: POST with guardian_consent=false
        Assert: Status 400, detail mentions guardian consent
        """
        # Arrange
        activity_name = "Chess Club"
        registration_data = {
            "student_name": "Frank Miller",
            "email": "frank@example.com",
            "grade_level": "10",
            "guardian_consent": False
        }
        
        # Act
        response = client.post(
            f"/activities/{activity_name}/signup",
            json=registration_data
        )
        
        # Assert
        assert response.status_code == 400
        data = response.json()
        assert "guardian" in data["detail"].lower()
    
    def test_duplicate_email_registration_rejected(self, client):
        """
        AAA Test: Duplicate email registration to same activity is rejected.
        
        Arrange: Register a student, then attempt to register same email again
        Act: POST with already-registered email
        Assert: Status 409 (conflict)
        """
        # Arrange
        activity_name = "Soccer Team"
        registration_data = {
            "student_name": "Grace Lee",
            "email": "grace_new@example.com",
            "grade_level": "11",
            "guardian_consent": True
        }
        
        # First registration
        response1 = client.post(
            f"/activities/{activity_name}/signup",
            json=registration_data
        )
        assert response1.status_code == 200
        
        # Act - Try to register same email again
        response2 = client.post(
            f"/activities/{activity_name}/signup",
            json=registration_data
        )
        
        # Assert
        assert response2.status_code == 409
        data = response2.json()
        assert "already registered" in data["detail"].lower()
    
    def test_duplicate_email_case_insensitive(self, client):
        """
        AAA Test: Email comparison is case-insensitive (normalized).
        
        Arrange: Register with lowercase email, try with uppercase
        Act: POST with uppercase version of same email
        Assert: Status 409 (conflict), shows normalization works
        """
        # Arrange
        activity_name = "Art Studio"
        
        # First registration with lowercase
        registration1 = {
            "student_name": "Henry Davis",
            "email": "henry@example.com",
            "grade_level": "9",
            "guardian_consent": True
        }
        response1 = client.post(
            f"/activities/{activity_name}/signup",
            json=registration1
        )
        assert response1.status_code == 200
        
        # Act - Try with uppercase version
        registration2 = {
            "student_name": "Henry Davis",
            "email": "HENRY@EXAMPLE.COM",
            "grade_level": "9",
            "guardian_consent": True
        }
        response2 = client.post(
            f"/activities/{activity_name}/signup",
            json=registration2
        )
        
        # Assert
        assert response2.status_code == 409
    
    def test_activity_full_rejection(self, client):
        """
        AAA Test: Cannot signup when activity is at full capacity.
        
        Arrange: Fill an activity with small capacity (Chess Club: 12 max)
        Act: POST signup when activity reaches max participants
        Assert: Status 409, detail mentions activity is full
        """
        # Arrange - Use Chess Club with 12 max capacity, currently 2 participants
        activity_name = "Chess Club"
        
        # Register 10 more students to fill the activity
        for i in range(10):
            registration = {
                "student_name": f"Student {i}",
                "email": f"student{i}@example.com",
                "grade_level": "10",
                "guardian_consent": True
            }
            response = client.post(
                f"/activities/{activity_name}/signup",
                json=registration
            )
            assert response.status_code == 200
        
        # Verify activity is now full
        activities = client.get("/activities").json()
        chess = activities["Chess Club"]
        assert chess["participant_count"] == 12
        assert chess["is_full"] is True
        
        # Act - Try to signup to full activity
        final_registration = {
            "student_name": "Too Late Student",
            "email": "toolate@example.com",
            "grade_level": "10",
            "guardian_consent": True
        }
        response = client.post(
            f"/activities/{activity_name}/signup",
            json=final_registration
        )
        
        # Assert
        assert response.status_code == 409
        data = response.json()
        assert "full" in data["detail"].lower()
    
    def test_nonexistent_activity_returns_404(self, client):
        """
        AAA Test: Signup to non-existent activity returns 404.
        
        Arrange: Valid registration data for non-existent activity
        Act: POST to activity that doesn't exist
        Assert: Status 404
        """
        # Arrange
        activity_name = "Nonexistent Activity"
        registration_data = {
            "student_name": "Iris Chen",
            "email": "iris@example.com",
            "grade_level": "10",
            "guardian_consent": True
        }
        
        # Act
        response = client.post(
            f"/activities/{activity_name}/signup",
            json=registration_data
        )
        
        # Assert
        assert response.status_code == 404
        data = response.json()
        assert "not found" in data["detail"].lower()
    
    def test_signup_response_format_and_content(self, client):
        """
        AAA Test: Signup response contains all expected fields with correct content.
        
        Arrange: Valid registration data
        Act: POST valid registration
        Assert: Response has message and registration object with all fields
        """
        # Arrange
        activity_name = "Debate Society"
        registration_data = {
            "student_name": "Jack Thompson",
            "email": "jack@example.com",
            "grade_level": "12",
            "goals": "Improve argumentation skills",
            "guardian_consent": True
        }
        
        # Act
        response = client.post(
            f"/activities/{activity_name}/signup",
            json=registration_data
        )
        
        # Assert
        assert response.status_code == 200
        data = response.json()
        
        # Check message format
        assert "message" in data
        assert data["registration"]["student_name"] in data["message"]
        assert activity_name in data["message"]
        
        # Check registration object
        reg = data["registration"]
        assert reg["student_name"] == "Jack Thompson"
        assert reg["email"] == "jack@example.com"
        assert reg["grade_level"] == "12"
        assert reg["goals"] == "Improve argumentation skills"
        assert reg["activity"] == activity_name
    
    def test_email_stored_as_normalized_lowercase(self, client):
        """
        AAA Test: Email is stored in normalized (lowercase) form.
        
        Arrange: Register with mixed-case email
        Act: POST with MixedCase email
        Assert: Stored email appears lowercase in activities list
        """
        # Arrange
        activity_name = "Theater Club"
        registration_data = {
            "student_name": "Kate Wilson",
            "email": "Kate.Wilson@Example.COM",
            "grade_level": "11",
            "guardian_consent": True
        }
        
        # Act
        response = client.post(
            f"/activities/{activity_name}/signup",
            json=registration_data
        )
        
        # Assert
        assert response.status_code == 200
        
        # Check that email is stored in lowercase
        activities = client.get("/activities").json()
        theater = activities["Theater Club"]
        assert "kate.wilson@example.com" in theater["participants"]
