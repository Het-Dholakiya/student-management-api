from flask import Flask, send_from_directory
from config import Config
from extensions import db
from models.students import Student
from api import student_bp
import api.student_routes

app = Flask(__name__,
            static_folder="frontend",
            static_url_path="/frontend")

app.config.from_object(Config)

db.init_app(app)
app.register_blueprint(student_bp,url_prefix="/api")

with app.app_context():
    db.create_all()

@app.route("/")
def home():
    return send_from_directory("frontend","index.html")

if __name__ == "__main__":
    app.run(debug=True)