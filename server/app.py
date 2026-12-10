from flask import Flask, make_response, jsonify, request
from flask_migrate import Migrate

from server.models import *

app = Flask(__name__)

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///app.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS']

migrate =Migrate(app=app,db=db)

db.init_app(app=app)

if __name__ == "__main__":
    app.run(debug=True, port=5555)