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

    exercises = []

    for name, category, equipment_needed in exercise_examples:

        exercise = Exercise(
            name=name,
            category=category,
            equipment_needed=equipment_needed
        )

        db.session.add(exercise)
        exercises.append(exercise)

    db.session.commit()

    # Create 10 random workouts
    workouts = []

    for _ in range(10):

        workout = Workout(
            date=fake.date_between(
                start_date="-30d",
                end_date="today"
            ),
            duration_minutes=random.randint(20, 90),
            notes=fake.sentence()
        )

        db.session.add(workout)
        workouts.append(workout)

    db.session.commit()

    # Add exercises to workouts
    for workout in workouts:

        selected_exercises = random.sample(exercises, 3)

        for exercise in selected_exercises:

            workout_exercise = WorkoutExercise(
                workout_id=workout.id,
                exercise_id=exercise.id,
                reps=random.randint(5, 20),
                sets=random.randint(2, 5),
                duration_seconds=random.randint(20, 120)
            )

            db.session.add(workout_exercise)

    db.session.commit()

    print("6 exercises successfully added!")
    print("10 workouts successfully added!")
    print("Workout exercises successfully added!")
