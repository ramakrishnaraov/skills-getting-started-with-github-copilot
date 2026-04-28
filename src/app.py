"""
High School Management System API

A super simple FastAPI application that allows students to view and sign up
for extracurricular activities at Mergington High School.
"""

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse
from pydantic import BaseModel, EmailStr, Field
import os
from pathlib import Path
from threading import Lock

app = FastAPI(title="Mergington High School API",
              description="API for viewing and signing up for extracurricular activities")

# Mount the static files directory
app.mount("/static", StaticFiles(directory=os.path.join(Path(__file__).parent,
          "static")), name="static")

# In-memory activity database
activities = {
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

activities_lock = Lock()


class Registration(BaseModel):
    student_name: str = Field(min_length=2, max_length=80)
    email: EmailStr
    grade_level: str = Field(min_length=1, max_length=20)
    goals: str = Field(default="", max_length=300)
    guardian_consent: bool


@app.get("/")
def root():
    return RedirectResponse(url="/static/index.html")


@app.get("/activities")
def get_activities():
    formatted_activities = {}
    for name, details in activities.items():
        participant_count = len(details["participants"])
        formatted_activities[name] = {
            **details,
            "participant_count": participant_count,
            "spots_left": details["max_participants"] - participant_count,
            "is_full": participant_count >= details["max_participants"],
        }

    return formatted_activities


@app.post("/activities/{activity_name}/signup")
def signup_for_activity(activity_name: str, registration: Registration):
    """Register a student for an activity"""
    # Validate activity exists
    if activity_name not in activities:
        raise HTTPException(status_code=404, detail="Activity not found")

    # Get the specific activity
    activity = activities[activity_name]

    if not registration.guardian_consent:
        raise HTTPException(
            status_code=400,
            detail="Guardian consent is required to complete registration",
        )

    normalized_email = str(registration.email).strip().lower()

    # Protect check-and-append from races under concurrent requests.
    with activities_lock:
        existing_emails = {
            str(existing_email).strip().lower()
            for existing_email in activity["participants"]
        }

        if normalized_email in existing_emails:
            raise HTTPException(status_code=409, detail="Student is already registered")

        if len(activity["participants"]) >= activity["max_participants"]:
            raise HTTPException(status_code=409, detail="This activity is already full")

        # Store participant by canonical email for this simple in-memory model
        activity["participants"].append(normalized_email)

    remaining_spots = activity["max_participants"] - len(activity["participants"])
    return {
        "message": (
            f"{registration.student_name} is registered for {activity_name}. "
            f"{remaining_spots} spots remaining."
        ),
        "registration": {
            "student_name": registration.student_name,
            "email": normalized_email,
            "grade_level": registration.grade_level,
            "goals": registration.goals,
            "activity": activity_name,
        },
    }


@app.delete("/activities/{activity_name}/participants/{participant_email}")
def unregister_participant(activity_name: str, participant_email: str):
    """Unregister a participant from an activity by email"""
    if activity_name not in activities:
        raise HTTPException(status_code=404, detail="Activity not found")

    activity = activities[activity_name]
    normalized_email = participant_email.strip().lower()

    with activities_lock:
        normalized_participants = [
            str(existing_email).strip().lower()
            for existing_email in activity["participants"]
        ]

        if normalized_email not in normalized_participants:
            raise HTTPException(status_code=404, detail="Participant not found")

        index_to_remove = normalized_participants.index(normalized_email)
        activity["participants"].pop(index_to_remove)

    return {
        "message": f"Unregistered {normalized_email} from {activity_name}",
        "activity": activity_name,
        "email": normalized_email,
    }
