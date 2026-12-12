from marshmallow import Schema, fields, post_load, validate
from models import Exercise, Workout, WorkoutExercise

# Serialization of schemas
class ExerciseSchema(Schema):
    id = fields.Integer(dump_only=True)
    name = fields.String()
    category = fields.String()
    equipment_needed = fields.Boolean()

class WorkoutSchema(Schema):
    id = fields.Integer(dump_only=True)
    date = fields.Date()
    duration_minutes = fields.Integer()
    notes = fields.String(allow_none=True)

class WorkoutExerciseSchema(Schema):
    id = fields.Integer(dump_only=True)
    workout_id = fields.Integer()
    exercise_id = fields.Integer()
    reps = fields.Integer()
    sets = fields.Integer()
    duration_seconds = fields.Integer(allow_none=True)

    exercise = fields.Nested(ExerciseSchema)

# inherits from workoutschema and adds workout exercises to provide more details
class WorkoutDetailSchema(WorkoutSchema):
    workout_exercises = fields.List(fields.Nested(WorkoutExerciseSchema))

# Inherits from exerciseschema and adds workouts to provide more details
class ExerciseDetailSchema(ExerciseSchema):
    workouts = fields.List(fields.Nested(WorkoutSchema))




# Schemas for creating data, validation and deserialization
class CreateExerciseSchema(Schema):
    name = fields.String(required=True, validate=validate.Length(min=2, max=50))
    category = fields.String(required=True, validate=validate.Length(min=2, max=50))
    equipment_needed = fields.Boolean(required=True)

    @post_load
    def create_exercice(self, data, **kwargs):
        return Exercise(**data)

class CreateWorkoutSchema(Schema):
    date = fields.Date(required=True)
    duration_minutes = fields.Integer(required=True, validate=validate.Range(min=1, max=120))
    notes = fields.String(allow_none=True, validate=validate.Length(max=100))

    @post_load
    def create_workout(self, data, **kwargs):
        return Workout(**data)
    
class CreateWorkoutExerciseSchema(Schema):
    reps = fields.Integer(allow_none=True, validate=validate.Range(min=1, max=40))
    sets = fields.Integer(allow_none=True, validate=validate.Range(min=1, max=40))
    duration_seconds = fields.Integer(allow_none=True,validate=validate.Range(min=1, max=7200))

    @post_load
    def create_workout_exercise(self,data, **kwargs):
        return WorkoutExercise(**data)



