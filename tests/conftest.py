"""
Pytest configuration and shared fixtures for FastAPI tests.
Ensures each test gets a fresh app instance with reset state.
"""

import pytest
import copy
from fastapi.testclient import TestClient
from threading import Lock


# Original activities data - used to reset state between tests
ORIGINAL_ACTIVITIES = {
    "Chess Club": {
        "description": "Learn strategies and compete in chess tournaments",
        "schedule": "Fridays, 3:30 PM - 5:00 PM",
        "location": "Room B12",
        "mentor": "Coach Lila Nguyen",
        "max_participants": 12,
        "participants": ["michael@mergington.edu", "daniel@mergington.edu"]
    },
    "Programming Class": {
        "description": "Learn programming fundamentals and build software projects",
        "schedule": "Tuesdays and Thursdays, 3:30 PM - 4:30 PM",
        "location": "Innovation Lab",
        "mentor": "Ms. Priya Patel",
        "max_participants": 20,
        "participants": ["emma@mergington.edu", "sophia@mergington.edu"]
    },
    "Gym Class": {
        "description": "Physical education and sports activities",
        "schedule": "Mondays, Wednesdays, Fridays, 2:00 PM - 3:00 PM",
        "location": "Main Gym",
        "mentor": "Mr. Jordan Rivera",
        "max_participants": 30,
        "participants": ["john@mergington.edu", "olivia@mergington.edu"]
    },
    "Soccer Team": {
        "description": "Team training, skill drills, and friendly matches",
        "schedule": "Tuesdays and Thursdays, 4:00 PM - 5:30 PM",
        "location": "Athletic Field",
        "mentor": "Coach Marco Alvarez",
        "max_participants": 24,
        "participants": ["liam@mergington.edu", "noah@mergington.edu"]
    },
    "Track and Field": {
        "description": "Sprint, distance, and field event practice",
        "schedule": "Mondays and Wednesdays, 4:00 PM - 5:30 PM",
        "location": "School Track",
        "mentor": "Coach Sarah Thompson",
        "max_participants": 26,
        "participants": ["ava@mergington.edu", "mia@mergington.edu"]
    },
    "Art Studio": {
        "description": "Explore painting, sketching, and mixed media projects",
        "schedule": "Wednesdays, 3:30 PM - 5:00 PM",
        "location": "Art Room A5",
        "mentor": "Ms. Elena Park",
        "max_participants": 18,
        "participants": ["grace@mergington.edu", "chloe@mergington.edu"]
    },
    "Theater Club": {
        "description": "Acting workshops and stage performance practice",
        "schedule": "Fridays, 4:00 PM - 5:30 PM",
        "location": "Auditorium",
        "mentor": "Mr. Nathan Brooks",
        "max_participants": 22,
        "participants": ["ella@mergington.edu", "zoe@mergington.edu"]
    },
    "Debate Society": {
        "description": "Develop argumentation, public speaking, and critical thinking",
        "schedule": "Tuesdays, 3:30 PM - 5:00 PM",
        "location": "Room C14",
        "mentor": "Ms. Hannah Lee",
        "max_participants": 16,
        "participants": ["ethan@mergington.edu", "lucas@mergington.edu"]
    },
    "Robotics Club": {
        "description": "Design, build, and program robots for school competitions",
        "schedule": "Thursdays, 3:30 PM - 5:00 PM",
        "location": "STEM Lab",
        "mentor": "Dr. Kevin Raman",
        "max_participants": 20,
        "participants": ["isabella@mergington.edu", "aiden@mergington.edu"]
    }
}


@pytest.fixture
def app():
    """
    Fixture that provides a fresh FastAPI app instance with reset state.
    Each test gets an independent copy of activities and a new Lock.
    """
    # Import here to avoid module-level side effects
    from src.app import app as fastapi_app
    from src import app as app_module
    
    # Reset activities to original state (deep copy to avoid mutations)
    app_module.activities.clear()
    app_module.activities.update(copy.deepcopy(ORIGINAL_ACTIVITIES))
    
    # Reset the Lock to a fresh instance
    app_module.activities_lock = Lock()
    
    yield fastapi_app
    
    # Cleanup after test (optional, but good practice)
    app_module.activities.clear()


@pytest.fixture
def client(app):
    """
    Fixture that provides a TestClient connected to the app.
    TestClient allows making HTTP requests without running a live server.
    """
    return TestClient(app)
