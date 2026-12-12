
from flask import Flask, make_response, jsonify, request
from flask_migrate import Migrate
from models import db, Exercise, Workout, WorkoutExercise
from schemas import ExerciseSchema, WorkoutSchema, WorkoutExerciseSchema, CreateExerciseSchema, CreateWorkoutExerciseSchema, CreateWorkoutSchema, WorkoutDetailSchema, ExerciseDetailSchema
from marshmallow import ValidationError
from sqlalchemy.exc import IntegrityError

app = Flask(__name__)


app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///app.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)


migrate = Migrate(app, db)

@app.route("/")
def home():
    return make_response(jsonify({"message": "Workout API home page"}))

@app.route("/workouts")
def get_workouts():
    workouts = Workout.query.all()
    workouts_data = WorkoutSchema(many=True).dump(workouts)

    return make_response(jsonify(workouts_data), 200)

@app.route("/workouts/<int:id>")
def get_one_workout(id):
    workout = Workout.query.get(id)

    if workout is None:
        return make_response(jsonify({"message": "Workout not found"}), 404)

    workout_data = WorkoutDetailSchema().dump(workout)
    return make_response(jsonify(workout_data), 200)

@app.route("/workouts", methods=["POST"])
def create_workout():
    data = request.get_json()

    try:
        workout = CreateWorkoutSchema().load(data)
        db.session.add(workout)
        db.session.commit()

        workout_data = WorkoutSchema().dump(workout)

        return make_response(jsonify(workout_data), 201)
    except ValidationError as error:
        return make_response(jsonify(error.messages), 400)
    except ValueError as error:
        return make_response(jsonify({"message": f"{error}"}), 400)
    except IntegrityError:
        db.session.rollback()
        return make_response(jsonify({"message": "Workout already exists"}), 400)


# cascade="all, delete-orphan" in models deletes the associated workoutexercise rows
@app.route("/workouts/<int:id>", methods=["DELETE"])
def delete_workout(id):
    workout = Workout.query.get(id)

    if not workout:
        return make_response(jsonify({"message": "Workout not found"}), 404)
    db.session.delete(workout)
    db.session.commit()

    return make_response(jsonify({}), 204)

@app.route("/exercises")
def get_exercises():
    exercises = Exercise.query.all()
    exercises_data = ExerciseSchema(many=True).dump(exercises)

    return make_response(jsonify(exercises_data), 200)

@app.route("/exercises/<int:id>")
def get_one_exercise(id):
    exercise = Exercise.query.get(id)

    if not exercise:
        return make_response(jsonify({"message": "exercise not found" }), 404)
    exercise_data = ExerciseDetailSchema().dump(exercise)

    return make_response(jsonify(exercise_data), 200)

@app.route("/exercises", methods=["POST"])
def create_exercise():
    data = request.get_json()

    try:
        exercise = CreateExerciseSchema().load(data)
        db.session.add(exercise)
        db.session.commit()

        exercise_data = ExerciseSchema().dump(exercise)
        return make_response(jsonify(exercise_data), 201)
    except ValidationError as error:
        return make_response(jsonify(error.messages), 400)
    except ValueError as error:
        return make_response(jsonify({"message": f"{error}"}), 400)
    except IntegrityError:
        db.session.rollback()
        return make_response(jsonify({"message": "Exercise already exists"}), 400)

@app.route("/exercises/<int:id>", methods=["DELETE"])
def delete_exercise(id):
    exercise = Exercise.query.get(id)

    if not exercise:
        return make_response(jsonify({"message": "exercise not found"}), 404)
    db.session.delete(exercise)
    db.session.commit()

    return make_response(jsonify({}), 204)

@app.route("/workouts/<int:workout_id>/exercises/<int:exercise_id>/workout_exercises", methods=["POST"])
def add_exercise_to_workout(workout_id, exercise_id):
    workout = Workout.query.get(workout_id)

    if not workout:
        return make_response(jsonify({"message": "Workout not found"}), 404)

    exercise = Exercise.query.get(exercise_id)

    if not exercise:
        return make_response(jsonify({"message": "Exercise not found"}), 404)

    data = request.get_json()

    try:
        workout_exercise = CreateWorkoutExerciseSchema().load(data)
        workout_exercise.workout_id = workout_id
        workout_exercise.exercise_id = exercise_id

        db.session.add(workout_exercise)
        db.session.commit()

        workout_exercise_data = WorkoutExerciseSchema().dump(workout_exercise)

        return make_response(jsonify(workout_exercise_data), 201)
    except ValidationError as error:
        return make_response(jsonify(error.messages), 400)
    except ValueError as error:
        return make_response(jsonify({"message": f"{error}"}), 400)
    except IntegrityError:
        db.session.rollback()
        return make_response(jsonify({"message": "Exercise is already in this workout"}), 400)

        
if __name__ == "__main__":
    app.run(debug=True, port=5555)
