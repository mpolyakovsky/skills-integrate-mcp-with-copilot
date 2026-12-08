# Mergington High School Activities API

A super simple FastAPI application that allows students to view and sign up for extracurricular activities.

## Features

- View all available extracurricular activities
- Sign up for activities (teachers only)
- View activity participants without logging in
- Sign in and out of a teacher account to manage registrations

## Getting Started

1. Install the dependencies:

   ```
   pip install -r requirements-dev.txt
   ```

2. Create a teacher account (repeat to add more teachers):

   ```
   python src/create_teacher.py
   ```

   This creates `src/teachers.json` with salted password hashes. The local
   credentials file is ignored by Git and should not be committed.

3. Run the application from the repository root:

   ```
   uvicorn src.app:app --reload
   ```

4. Open your browser and go to:
   - API documentation: http://localhost:8000/docs
   - Alternative documentation: http://localhost:8000/redoc

Set `COOKIE_SECURE=true` when serving the application over HTTPS. The default
is suitable only for local HTTP development.

## API Endpoints

| Method | Endpoint                                                          | Description                                                          |
| ------ | ----------------------------------------------------------------- | -------------------------------------------------------------------- |
| GET    | `/activities`                                                     | Get activities and participants (public)                             |
| GET    | `/auth/session`                                                   | Check the current login status                                        |
| POST   | `/auth/login`                                                     | Sign in with a teacher username and password                          |
| POST   | `/auth/logout`                                                    | Sign out                                                              |
| POST   | `/activities/{activity_name}/signup?email=student@mergington.edu` | Register a student (teacher login required)                           |
| DELETE | `/activities/{activity_name}/unregister?email=student@mergington.edu` | Unregister a student (teacher login required)                      |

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

Activity and participant data is stored in memory and resets when the server
restarts. Teacher credentials are stored separately in the ignored local
`src/teachers.json` file.
