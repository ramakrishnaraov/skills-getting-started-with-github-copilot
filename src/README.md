# Mergington High School Activities API

A super simple FastAPI application that allows students to view and sign up for extracurricular activities.

## Features

- View all available extracurricular activities with live seat availability
- Register students with name, email, grade level, and optional goals
- Prevent duplicate registrations and over-capacity signups

## Getting Started

1. Install the dependencies:

   ```
   pip install fastapi uvicorn
   ```

2. Run the application:

   ```
   python app.py
   ```

3. Open your browser and go to:
   - API documentation: http://localhost:8000/docs
   - Alternative documentation: http://localhost:8000/redoc

## API Endpoints

| Method | Endpoint                     | Description                                                         |
| ------ | ---------------------------- | ------------------------------------------------------------------- |
| GET    | `/activities`                | Get all activities with details, seat count, and full/open status  |
| POST   | `/activities/{activity_name}/signup` | Register a student for an activity using a JSON body               |

### Signup Request Body

```json
{
   "student_name": "Alex Johnson",
   "email": "alex@mergington.edu",
   "grade_level": "10",
   "goals": "Improve teamwork and confidence",
   "guardian_consent": true
}
```

## Data Model

The application uses a simple data model with meaningful identifiers:

1. **Activities** - Uses activity name as identifier:

   - Description
   - Schedule
   - Maximum number of participants allowed
   - List of student emails who are signed up

2. **Students** - Uses email as identifier:
   - Name
   - Grade level

All data is stored in memory, which means data will be reset when the server restarts.
