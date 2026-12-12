# Flask-SQLAlchemy-Summative-Lab

## Table of Contents
- [Overview](#overview)
- [Features](#features)
- [Technologies Used](#technologies-used)
- [Project Structure](#project-structure)
- [Data Model](#data-model)
- [Seed Data](#seed-data)
- [Validations](#validations)
- [Local Setup](#local-setup)
- [API Reference](#api-reference)
- [Trying the API in Insomnia](#trying-the-api-in-insomnia)
- [Troubleshooting](#troubleshooting)
- [Known Issues](#known-issues)
- [Potential Improvements](#potential-improvements)

## Overview
**Flask-SQLAlchemy-Summative-Lab** is the backend API for a workout application. It stores **exercises** (such as Push-ups or Treadmill Run) and **workouts** (a session on a given day), and lets you add exercises to a workout with the number of reps, sets and the duration for each one.

The API is built with **Flask**, uses **SQLAlchemy** to store the data in a SQLite database, and uses **Marshmallow** to check incoming data and turn database objects into JSON. The database tables are created with **Flask-Migrate**.

### Purpose
- Practice defining models and relationships with Flask-SQLAlchemy, including a join table that holds extra data
- Practice protecting data with table constraints, model validations and schema validations
- Practice serializing and deserializing data with Marshmallow schemas
- Practice building a REST API with routes, HTTP methods, JSON responses and status codes
- Practice seeding a database and managing its structure with migrations

## Features

### Core Features
- **View Workouts** — list every workout, or view one workout together with its exercises and the reps, sets and duration of each
- **Create Workouts** — add a workout with a date, a duration in minutes and optional notes
- **Delete Workouts** — remove a workout; the exercises added to it are removed from it as well
- **View Exercises** — list every exercise, or view one exercise together with the workouts it appears in
- **Create Exercises** — add an exercise with a name, a category and whether equipment is needed
- **Delete Exercises** — remove an exercise; its entries in workouts are removed as well
- **Add an Exercise to a Workout** — link an exercise to a workout with its reps, sets and duration in seconds

### Data Protection Features
- **Three Layers of Validation** — table constraints in the database, validations in the models and validations in the Marshmallow schemas (see [Validations](#validations))
- **No Duplicates** — an exercise name can only be used once, and an exercise can only be added to the same workout once
- **Clear Error Messages** — the API replies with a short JSON message and a status code such as `400` or `404` when something goes wrong

## Technologies Used

### Language
- **Python 3** — developed with Python 3.14

### Third-Party Packages
- **Flask** — the web framework that provides the routes
- **Flask-SQLAlchemy** — connects Flask to the database and provides the models
- **Flask-Migrate** (with Alembic) — creates and updates the database tables from the models
- **Marshmallow** — checks incoming data and turns model objects into JSON
- **Faker** — creates the random dates used in the seed file
- **Werkzeug** — the toolkit Flask is built on

The exact versions are listed in `requirements.txt` and in the `Pipfile`.

### Tools
- **Insomnia**, **Postman** or **curl** — useful for trying the API endpoints directly

## Project Structure

```
Flask-SQLAlchemy-Summative-Lab/
├── server/
│   ├── app.py          # the Flask app: all routes
│   ├── models.py       # the database models, relationships, constraints and model validations
│   ├── schemas.py      # the Marshmallow schemas for output and for validating input
│   ├── seed.py         # clears the tables and adds example data
│   ├── migrations/     # database migration files created by Flask-Migrate
│   └── instance/       # holds app.db, the SQLite database (created automatically, not committed)
├── requirements.txt    # packages to install with pip
├── Pipfile             # the same dependencies, for pipenv
├── LICENSE
└── README.md
```

- `app.py` creates the app, connects it to the database and defines every route. It imports the models and the schemas
- `models.py` defines `Exercise`, `Workout` and `WorkoutExercise`
- `schemas.py` has one set of schemas for **showing** data and another set for **creating** data. The creating schemas check the input and build a model object from it
- Run every command from inside the `server/` folder

## Data Model

There are three models.

### Exercise (`exercises` table)
| Field | Type | Description |
|---|---|---|
| `id` | whole number | primary key, assigned automatically |
| `name` | text | the exercise's name, unique |
| `category` | text | the type of exercise, for example `Strength`, `Cardio` or `Core` |
| `equipment_needed` | true or false | whether equipment is needed, `false` by default |

### Workout (`workouts` table)
| Field | Type | Description |
|---|---|---|
| `id` | whole number | primary key, assigned automatically |
| `date` | date | the day of the workout, written `YYYY-MM-DD`; today's date by default |
| `duration_minutes` | whole number | how long the workout lasted |
| `notes` | text | optional notes about the workout, up to 100 characters |

### WorkoutExercise (`workout_exercises` join table)
| Field | Type | Description |
|---|---|---|
| `id` | whole number | primary key, assigned automatically |
| `workout_id` | whole number | foreign key to `workouts` |
| `exercise_id` | whole number | foreign key to `exercises` |
| `reps` | whole number | repetitions, optional |
| `sets` | whole number | sets, optional |
| `duration_seconds` | whole number | how long the exercise was done, optional |

### Relationships
- A `Workout` has many `WorkoutExercise` rows, and a `WorkoutExercise` belongs to one `Workout`
- An `Exercise` has many `WorkoutExercise` rows, and a `WorkoutExercise` belongs to one `Exercise`
- A `Workout` has many `Exercise` objects through `WorkoutExercise` (`workout.exercises`)
- An `Exercise` has many `Workout` objects through `WorkoutExercise` (`exercise.workouts`)
- Deleting a workout or an exercise also deletes its `WorkoutExercise` rows (`cascade="all, delete-orphan"`). The exercise or workout on the other side is not deleted

## Seed Data

`seed.py` clears the three tables (workout exercises first, then workouts, then exercises) and fills them with example data:

**6 exercises**

| Name | Category | Equipment needed |
|---|---|---|
| Push-ups | Strength | no |
| Squats | Strength | no |
| Bench Press | Strength | yes |
| Treadmill Run | Cardio | yes |
| Plank | Core | no |
| Dumbbell Row | Strength | yes |

**10 workouts**, each with:
- a random date within the last 30 days (made with Faker)
- a random duration of 20 to 90 minutes
- a note picked at random from 12 sample notes, such as "Short session before work."

**30 workout exercises**: every workout gets 3 different exercises, picked at random from the 6 above. Each one has random reps (5 to 20), sets (2 to 5) and duration (20 to 120 seconds).

Because the data is random, your workouts and their exercises will differ from the examples in this README. Run `python seed.py` again at any time to reset the data.

## Validations

### Table Constraints (checked by the database)
- An exercise `name` must be unique
- `duration_minutes` must be greater than 0 (`ck_workout_duration`)
- An exercise can only be added to a given workout once (`uq_workout_exercise`)
- Required columns cannot be empty (`nullable=False`)

### Model Validations (checked in Python before saving)
- An exercise `name` must have at least 2 characters, and extra spaces are removed
- A workout's `duration_minutes` must be greater than 0

### Schema Validations (checked when data arrives)
- Required fields: `name`, `category` and `equipment_needed` for an exercise; `date` and `duration_minutes` for a workout
- Exercise `name` and `category` must each be 2 to 50 characters
- Workout `duration_minutes` must be between 1 and 120, and `notes` can be at most 100 characters
- `reps` and `sets` must be between 1 and 40, and `duration_seconds` between 1 and 7200

## Local Setup

### Requirements
- Python 3 (developed with Python 3.14)
- A terminal or command prompt

### Installation
1. Clone the repository:
   ```
   git clone <your-repo-url>
   ```
2. Go into the project folder:
   ```
   cd Flask-SQLAlchemy-Summative-Lab
   ```
3. Create a virtual environment:
   ```
   python3 -m venv .venv
   ```
4. Activate it:
   ```
   source .venv/bin/activate
   ```
   On Windows, use `.venv\Scripts\activate` instead.
5. Install the packages:
   ```
   pip install -r requirements.txt
   ```
   If you prefer pipenv, run `pipenv install` and then `pipenv shell` instead of steps 3 to 5.

### Setting Up the Database
Go into the `server/` folder, create the tables and add the example data:
```
cd server
flask db upgrade head
python seed.py
```
The seed file clears the tables first, so you can run it again at any time to reset the data. It adds 6 exercises, 10 workouts with random dates, durations and notes, and 3 different exercises for each workout (see [Seed Data](#seed-data)).

If the `migrations/` folder is missing (for example in a fresh project), create it first with `flask db init` and `flask db migrate -m "create workout tables"`, and then run `flask db upgrade head`.

### Running the API
Go into the `server/` folder (skip this if you are already in it) and start the API:
```
cd server
flask run --port 5555
```
You can also use:
```
python app.py
```
If you open a new terminal, go to the project folder and activate the virtual environment again before running these commands.
Wait for a line saying `Running on http://127.0.0.1:5555`, and leave the terminal open. Press `Ctrl+C` to stop the API. Without `--port 5555`, `flask run` uses port 5000.

## API Reference

The API sends and receives JSON. The base URL is `http://127.0.0.1:5555`. When sending data, set the header `Content-Type: application/json`. JSON must be valid, so use `true` and `false` in lower case. Responses list their fields in alphabetical order.

| Method | Endpoint | Purpose | Success |
|---|---|---|---|
| `GET` | `/` | Welcome message | `200` |
| `GET` | `/workouts` | List all workouts | `200` |
| `GET` | `/workouts/<id>` | Show one workout with its exercises, reps, sets and duration | `200` |
| `POST` | `/workouts` | Create a workout | `201` |
| `DELETE` | `/workouts/<id>` | Delete a workout and its workout exercises | `204` |
| `GET` | `/exercises` | List all exercises | `200` |
| `GET` | `/exercises/<id>` | Show one exercise with the workouts it appears in | `200` |
| `POST` | `/exercises` | Create an exercise | `201` |
| `DELETE` | `/exercises/<id>` | Delete an exercise and its workout exercises | `204` |
| `POST` | `/workouts/<workout_id>/exercises/<exercise_id>/workout_exercises` | Add an exercise to a workout | `201` |

There are no update endpoints, and an exercise cannot be removed from a workout on its own.

### List All Workouts
`GET /workouts` returns a list of every workout. If there are none, it returns an empty list `[]`.
```
curl http://127.0.0.1:5555/workouts
```
```json
[
  {
    "date": "2026-12-01",
    "duration_minutes": 45,
    "id": 1,
    "notes": "Short session before work."
  },
  ...
]
```

### Show One Workout
`GET /workouts/<id>` returns the workout with its exercises. Each entry in `workout_exercises` includes the reps, sets and duration of that exercise in this workout.
```
curl http://127.0.0.1:5555/workouts/1
```
```json
{
  "date": "2026-12-01",
  "duration_minutes": 45,
  "id": 1,
  "notes": "Short session before work.",
  "workout_exercises": [
    {
      "duration_seconds": 60,
      "exercise": {
        "category": "Strength",
        "equipment_needed": false,
        "id": 1,
        "name": "Push-ups"
      },
      "exercise_id": 1,
      "id": 1,
      "reps": 15,
      "sets": 3,
      "workout_id": 1
    }
  ]
}
```
If there is no workout with that ID, the status is `404`:
```json
{ "message": "Workout not found" }
```

### Create a Workout
`POST /workouts` creates a workout. `date` and `duration_minutes` are required. `notes` is optional.
```
curl -X POST http://127.0.0.1:5555/workouts \
  -H "Content-Type: application/json" \
  -d '{"date": "2026-12-12", "duration_minutes": 40, "notes": "Weekend session"}'
```
Status `201`:
```json
{
  "date": "2026-12-12",
  "duration_minutes": 40,
  "id": 11,
  "notes": "Weekend session"
}
```
If the data is not valid, the status is `400` and the body says which field is wrong:
```json
{ "duration_minutes": ["Must be greater than or equal to 1 and less than or equal to 120."] }
```
```json
{ "date": ["Missing data for required field."] }
```

### Delete a Workout
`DELETE /workouts/<id>` removes the workout and its entries in `workout_exercises`. The exercises themselves stay.
```
curl -X DELETE http://127.0.0.1:5555/workouts/11
```
Status `204` with no body. If the ID does not exist, the status is `404` with `{ "message": "Workout not found" }`.

### List All Exercises
`GET /exercises` returns a list of every exercise.
```
curl http://127.0.0.1:5555/exercises
```
```json
[
  {
    "category": "Strength",
    "equipment_needed": false,
    "id": 1,
    "name": "Push-ups"
  },
  ...
]
```

### Show One Exercise
`GET /exercises/<id>` returns the exercise with the workouts it appears in.
```
curl http://127.0.0.1:5555/exercises/1
```
```json
{
  "category": "Strength",
  "equipment_needed": false,
  "id": 1,
  "name": "Push-ups",
  "workouts": [
    {
      "date": "2026-12-01",
      "duration_minutes": 45,
      "id": 1,
      "notes": "Short session before work."
    }
  ]
}
```
If there is no exercise with that ID, the status is `404` with `{ "message": "exercise not found" }`.

### Create an Exercise
`POST /exercises` creates an exercise. `name`, `category` and `equipment_needed` are all required.
```
curl -X POST http://127.0.0.1:5555/exercises \
  -H "Content-Type: application/json" \
  -d '{"name": "Romanian Deadlift", "category": "Strength", "equipment_needed": true}'
```
Status `201`:
```json
{
  "category": "Strength",
  "equipment_needed": true,
  "id": 7,
  "name": "Romanian Deadlift"
}
```

| Status | Body | Meaning |
|---|---|---|
| `400` | `{ "name": ["Length must be between 2 and 50."] }` | a field is missing or does not pass the schema validations |
| `400` | `{ "message": "name must be at least 2 characters long" }` | the model validation rejected the value |
| `400` | `{ "message": "Exercise already exists" }` | an exercise with that name is already in the database |

### Delete an Exercise
`DELETE /exercises/<id>` removes the exercise and its entries in `workout_exercises`. The workouts themselves stay.
```
curl -X DELETE http://127.0.0.1:5555/exercises/7
```
Status `204` with no body. If the ID does not exist, the status is `404` with `{ "message": "exercise not found" }`.

### Add an Exercise to a Workout
`POST /workouts/<workout_id>/exercises/<exercise_id>/workout_exercises` adds an existing exercise to an existing workout. `reps`, `sets` and `duration_seconds` are all optional.

The seed gives each workout 3 of the 6 exercises at random, so pick an exercise that is not in the workout yet (check with `GET /workouts/1`). The example below assumes exercise `6` is not in workout `1`.
```
curl -X POST http://127.0.0.1:5555/workouts/1/exercises/6/workout_exercises \
  -H "Content-Type: application/json" \
  -d '{"sets": 3, "reps": 12}'
```
Status `201`:
```json
{
  "duration_seconds": null,
  "exercise": {
    "category": "Strength",
    "equipment_needed": true,
    "id": 6,
    "name": "Dumbbell Row"
  },
  "exercise_id": 6,
  "id": 31,
  "reps": 12,
  "sets": 3,
  "workout_id": 1
}
```

| Status | Body | Meaning |
|---|---|---|
| `400` | `{ "reps": ["Must be greater than or equal to 1 and less than or equal to 40."] }` | a value does not pass the schema validations |
| `400` | `{ "message": "Exercise is already in this workout" }` | this exercise has already been added to this workout |
| `404` | `{ "message": "Workout not found" }` | there is no workout with that ID |
| `404` | `{ "message": "Exercise not found" }` | there is no exercise with that ID |

## Trying the API in Insomnia
Choose the method, enter the URL, and for `POST` requests open **Body**, choose **JSON** and paste the JSON from the examples above. A good order for testing:

1. `GET /workouts` and `GET /exercises` return the seeded data
2. `GET /workouts/1` shows the nested exercises, and `GET /workouts/999` returns `404`
3. `POST /workouts` with valid data returns `201`, and with `{}` or a `duration_minutes` of `500` returns `400`
4. `POST /exercises` twice with the same name returns `201` and then `400`
5. Add an exercise that is not yet in the workout, then repeat the same request to get `400`
6. `DELETE /workouts/<id>`, then `GET /workouts/<id>` returns `404` while the exercises are still listed

## Troubleshooting

- **`no such table: workouts`** — the tables have not been created. From the `server/` folder, run `flask db upgrade head`, then `python seed.py`
- **Commands cannot find the app, or `migrations/` is created in the wrong place** — run every command from inside the `server/` folder
- **`flask: command not found` or `ModuleNotFoundError`** — the virtual environment is not active, or the packages are not installed. Activate it and run `pip install -r requirements.txt`
- **`Target database is not up to date` or `Can't locate revision`** — the database and the `migrations/` folder disagree. While the project is new, delete `server/instance/app.db`, run `flask db upgrade head` and then `python seed.py`
- **A `POST` returns an HTML error page with status `400` or `415`** — the body is not valid JSON, or the `Content-Type` header is not `application/json`. Check that you used `true` and not `True`
- **A `POST` to `/exercises` returns `400` with an error about the name or category** — check that both are 2 to 50 characters long, and that the name is not already used by another exercise

## Known Issues
- **No update endpoints.** The lab does not require them, so a workout or exercise cannot be changed once created, and an exercise cannot be removed from a workout without deleting one of them
- **A workout exercise can be empty.** Reps, sets and duration are all optional, so a request with `{}` is accepted
- **Any category is accepted.** The category is free text, so `Strength` and `strength` are saved as different values
- **Error messages are not fully consistent.** Most `404` messages start with a capital letter, but the two for a missing exercise on `GET` and `DELETE /exercises/<id>` do not
- **No login.** Anyone who can reach the API can change the data, and debug mode is on, so run it on your own computer only
- **No paging.** The list endpoints return every record at once
- **A deprecation warning may appear.** The routes use `Query.get()`, which newer versions of SQLAlchemy mark as legacy. It still works
- **No automated tests yet**

## Potential Improvements
- **Update Endpoints** — add `PATCH` routes for workouts, exercises and the reps, sets and duration of a workout exercise
- **Remove an Exercise from a Workout** — add a `DELETE` route for a single workout exercise
- **Require Reps or Duration** — reject a workout exercise that has neither
- **Limit the Categories** — accept only a fixed list such as Strength, Cardio, Flexibility and Balance
- **Paging and Filtering** — return workouts a page at a time and filter them by date
- **Automated Tests** — add `pytest` tests for the routes, the models and the schemas
- **Login** — require authentication before the data can be changed
