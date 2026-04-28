"""
Tests for DELETE /activities/{activity_name}/participants/{participant_email} endpoint.
Tests the unregistration functionality with edge cases.
"""

import pytest


class TestDeleteHappyPath:
    """Happy path tests for participant deletion."""
    
    def test_valid_participant_deletion(self, client):
        """
        AAA Test: Valid participant deletion removes them from activity.
        
        Arrange: Register a new participant, then delete them
        Act: DELETE the registered participant
        Assert: Status 200, participant removed from participants list
        """
        # Arrange - First register a participant
        activity_name = "Programming Class"
        registration_data = {
            "student_name": "Leon Garcia",
            "email": "leon@example.com",
            "grade_level": "10",
            "guardian_consent": True
        }
        
        signup_response = client.post(
            f"/activities/{activity_name}/signup",
            json=registration_data
        )
        assert signup_response.status_code == 200
        
        # Verify participant was added
        activities = client.get("/activities").json()
        prog_class = activities["Programming Class"]
        initial_count = prog_class["participant_count"]
        assert "leon@example.com" in prog_class["participants"]
        
        # Act
        delete_response = client.delete(
            f"/activities/{activity_name}/participants/leon@example.com"
        )
        
        # Assert
        assert delete_response.status_code == 200
        
        # Verify participant was removed
        activities = client.get("/activities").json()
        prog_class = activities["Programming Class"]
        assert prog_class["participant_count"] == initial_count - 1
        assert "leon@example.com" not in prog_class["participants"]
    
    def test_delete_from_different_activities(self, client):
        """
        AAA Test: Deletion from one activity doesn't affect others.
        
        Arrange: Register same email to two activities, delete from only one
        Act: DELETE from first activity
        Assert: Removed from first activity only, still in second activity
        """
        # Arrange - Register to two activities
        registration_data = {
            "student_name": "Maria Gonzalez",
            "email": "maria@example.com",
            "grade_level": "11",
            "guardian_consent": True
        }
        
        activity1 = "Chess Club"
        activity2 = "Soccer Team"
        
        client.post(f"/activities/{activity1}/signup", json=registration_data)
        client.post(f"/activities/{activity2}/signup", json=registration_data)
        
        # Verify registered to both
        activities = client.get("/activities").json()
        assert "maria@example.com" in activities[activity1]["participants"]
        assert "maria@example.com" in activities[activity2]["participants"]
        
        # Act - Delete from first activity only
        delete_response = client.delete(
            f"/activities/{activity1}/participants/maria@example.com"
        )
        
        # Assert
        assert delete_response.status_code == 200
        
        activities = client.get("/activities").json()
        assert "maria@example.com" not in activities[activity1]["participants"]
        assert "maria@example.com" in activities[activity2]["participants"]


class TestDeleteErrors:
    """Test error cases for participant deletion."""
    
    def test_delete_nonexistent_participant(self, client):
        """
        AAA Test: Deleting participant not in activity returns 404.
        
        Arrange: Activity exists but participant not registered
        Act: DELETE non-existent participant
        Assert: Status 404
        """
        # Arrange
        activity_name = "Robotics Club"
        email = "nonexistent@example.com"
        
        # Act
        response = client.delete(
            f"/activities/{activity_name}/participants/{email}"
        )
        
        # Assert
        assert response.status_code == 404
        data = response.json()
        assert "not found" in data["detail"].lower()
    
    def test_delete_from_nonexistent_activity(self, client):
        """
        AAA Test: Deleting from non-existent activity returns 404.
        
        Arrange: Activity doesn't exist
        Act: DELETE from non-existent activity
        Assert: Status 404
        """
        # Arrange
        activity_name = "Nonexistent Activity"
        email = "test@example.com"
        
        # Act
        response = client.delete(
            f"/activities/{activity_name}/participants/{email}"
        )
        
        # Assert
        assert response.status_code == 404
        data = response.json()
        assert "activity" in data["detail"].lower()
    
    def test_delete_with_case_insensitive_email(self, client):
        """
        AAA Test: Email matching for deletion is case-insensitive.
        
        Arrange: Register with lowercase, delete with uppercase
        Act: DELETE with different case email
        Assert: Status 200, participant still deleted (normalization applies)
        """
        # Arrange
        activity_name = "Track and Field"
        registration_data = {
            "student_name": "Nina Patel",
            "email": "nina@example.com",
            "grade_level": "9",
            "guardian_consent": True
        }
        
        client.post(f"/activities/{activity_name}/signup", json=registration_data)
        
        # Act - Delete with uppercase email
        response = client.delete(
            f"/activities/{activity_name}/participants/NINA@EXAMPLE.COM"
        )
        
        # Assert
        assert response.status_code == 200
        
        activities = client.get("/activities").json()
        assert "nina@example.com" not in activities[activity_name]["participants"]
