"""
Tests for GET /activities endpoint.
Tests the retrieval of all available extracurricular activities.
"""

import pytest


class TestGetActivities:
    """Test suite for retrieving activities list."""
    
    def test_get_activities_returns_all_activities(self, client):
        """
        AAA Test: Verify GET /activities returns all 9 activities with correct structure.
        
        Arrange: Client is ready to make requests
        Act: Call GET /activities
        Assert: Status 200 and all 9 activities are in response
        """
        # Act
        response = client.get("/activities")
        
        # Assert
        assert response.status_code == 200
        data = response.json()
        
        # Verify all 9 activities are present
        expected_activities = {
            "Chess Club", "Programming Class", "Gym Class", "Soccer Team",
            "Track and Field", "Art Studio", "Theater Club", "Debate Society",
            "Robotics Club"
        }
        assert set(data.keys()) == expected_activities
        assert len(data) == 9
    
    def test_activity_response_structure(self, client):
        """
        AAA Test: Verify each activity has required fields with correct calculations.
        
        Arrange: Client is ready to make requests
        Act: Call GET /activities
        Assert: Each activity has required fields and calculations are correct
        """
        # Arrange
        required_fields = {
            "description", "schedule", "location", "mentor",
            "max_participants", "participants", "participant_count",
            "spots_left", "is_full"
        }
        
        # Act
        response = client.get("/activities")
        data = response.json()
        
        # Assert - Check structure for each activity
        for activity_name, activity_data in data.items():
            # Verify all required fields exist
            assert required_fields.issubset(activity_data.keys()), \
                f"Activity '{activity_name}' missing required fields"
            
            # Verify calculations are correct
            participant_count = activity_data["participant_count"]
            max_participants = activity_data["max_participants"]
            spots_left = activity_data["spots_left"]
            is_full = activity_data["is_full"]
            
            assert participant_count == len(activity_data["participants"]), \
                f"participant_count mismatch for {activity_name}"
            
            assert spots_left == (max_participants - participant_count), \
                f"spots_left calculation incorrect for {activity_name}"
            
            assert is_full == (participant_count >= max_participants), \
                f"is_full calculation incorrect for {activity_name}"
    
    def test_activity_initial_participant_counts(self, client):
        """
        AAA Test: Verify initial participant counts match expected values.
        
        Arrange: Client is ready, activities have initial 2 participants each
        Act: Call GET /activities
        Assert: Each activity shows exactly 2 participants initially
        """
        # Act
        response = client.get("/activities")
        data = response.json()
        
        # Assert - All activities start with 2 participants
        for activity_name, activity_data in data.items():
            assert activity_data["participant_count"] == 2, \
                f"{activity_name} should start with 2 participants"
            assert len(activity_data["participants"]) == 2, \
                f"{activity_name} participants list should have length 2"
    
    def test_activity_none_full_initially(self, client):
        """
        AAA Test: Verify no activities are full at the start.
        
        Arrange: Client is ready, all activities have room (2/12+)
        Act: Call GET /activities
        Assert: No activity has is_full = true
        """
        # Act
        response = client.get("/activities")
        data = response.json()
        
        # Assert - No activity is full initially
        for activity_name, activity_data in data.items():
            assert activity_data["is_full"] is False, \
                f"{activity_name} should not be full initially"
            assert activity_data["spots_left"] > 0, \
                f"{activity_name} should have spots available"
