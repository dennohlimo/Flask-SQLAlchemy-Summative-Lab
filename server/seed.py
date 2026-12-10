from server.app import app, db, Exercise
from faker import Faker
import random

fake = Faker()




with app.app_context():
    # Clear existing records
    db.session.query(Exercise).delete
    db.session.commit()