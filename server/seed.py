from server.app import app, db, Exercise, WorkoutExercise, Workout
from faker import Faker
import random

fake = Faker()

exercise_examples = [
    ("Push-ups", "Strength", False),
    ("Squats", "Strength", False),
    ("Bench Press", "Strength", True),
    ("Treadmill Run", "Cardio", True),
    ("Plank", "Core", False),
    ("Dumbbell Row", "Strength", True),
]


with app.app_context():
    # Clear all existing records
    db.session.query(Exercise).delete()
    db.session.query(Workout).delete()
    db.session.query(WorkoutExercise).delete()
    db.session.commit()