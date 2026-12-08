from flask import Flask, send_from_directory
from config import Config
from extensions import db, migrate
from models.students import Student
from api import student_bp
import api.student_routes
from utils import error_response
import logging
from logging.handlers import RotatingFileHandler
import os 

os.makedirs("logs", exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s: %(message)s"
)

app = Flask(__name__,
            static_folder="frontend",
            static_url_path="/frontend")

app.config.from_object(Config)

file_handler = RotatingFileHandler(
    "logs/app.log",
    maxBytes=1024 * 1024,
    backupCount=5
)

file_handler.setLevel(logging.INFO)

file_handler.setFormatter(
    logging.Formatter("%(asctime)s %(levelname)s: %(message)s")
)

app.logger.addHandler(file_handler)
db.init_app(app)
migrate.init_app(app,db)
app.register_blueprint(student_bp,url_prefix="/api")

with app.app_context():
    db.create_all()

@app.route("/")
def home():
    return send_from_directory("frontend","index.html")

@app.errorhandler(400)
def bad_request(error):
    return error_response("Bad Request", 400)

@app.errorhandler(404)
def not_found(error):
    return error_response("Resource Not Found", 404)

@app.errorhandler(500)
def internal_server_error(error):
    app.logger.exception("Unexpected server error")
    return error_response("Internal Server Error", 500)


if __name__ == "__main__":
    app.run(debug=True)
