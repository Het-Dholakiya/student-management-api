from extensions import db 

class Student(db.Model):
    id = db.Column(db.Integer, primary_key = True)
    name = db.Column(db.String(100), nullable = False)
    email = db.Column(db.String(100), nullable = False, unique = True)
    course = db.Column(db.String(50), nullable = False, index = True)
    semester = db.Column(db.Integer, nullable = False)
    marks = db.Column(db.Float,nullable = False)