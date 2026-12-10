from flask import jsonify, request, current_app
from api import student_bp
from models.students import Student
from extensions import db
from utils import error_response, commit_changes, success_response

def student_to_dict(student):
    return {
        "id" : student.id,
        "name": student.name,
        "email": student.email,
        "course": student.course,
        "semester": student.semester,
        "marks": student.marks
    }

def validate_student_data(data, student_id=None):
    if not isinstance(data, dict):
        return "JSON object is required"
        
    name = data.get("name")
    email = data.get("email")
    course = data.get("course")
    semester = data.get("semester")
    marks = data.get("marks")

    if name is None or email is None or course is None or semester is None or marks is None:
        return "All fields are required"
    
    if not isinstance(name,str) or not isinstance(email,str) or not isinstance(course,str) or type(semester) is not int or not isinstance(marks,(int,float)) or isinstance(marks, bool):
        return "Name, email and course must be strings; semester must be an integer and marks must be numeric"
    
    if name.strip() == "":
        return "Name is Empty"
    
    if email.strip() == "":
        return "Email is Empty"
    
    if course.strip() == "":
        return "Course is Empty"
    
    if semester < 1 or semester > 8:
        return "Semester must be between 1 and 8"
    
    if marks < 0 or marks > 100:
        return "Marks must be between 0 and 100"
    
    existing_student = Student.query.filter_by(email=email.strip()).first()
    
    if existing_student and existing_student.id != student_id:
        return "Email already exists"

    return None

def validate_patch_data(data,student_id):

    if not isinstance(data,dict):
        return "JSON object is required"
    
    if not data:
        return "Data is Empty"
    
    allowed_fields = {"name","email","course","semester","marks"}

    if data.keys() - allowed_fields:
        return "Invalid field"
    
    for field in data:

        if field == "name":

            if not isinstance(data[field],str):
                return "Name must be string"
            
            if data[field].strip() == "":
                return "Name is Empty"
            

        elif field == "email":

            if not isinstance(data[field],str):
                return "Email must be string"
            
            if data[field].strip() == "":
                return "Email is Empty"
            
            is_student_exist = Student.query.filter_by(email = data[field].strip()).first()

            if is_student_exist and is_student_exist.id != student_id:
                return "Email already exists"
            

        elif field == "course":

            if not isinstance(data[field],str):
                return "Course must be string"
            
            if data[field].strip() == "":
                return "Course is Empty"
            

        elif field == "semester":

            if type(data[field]) is not int:
                return "Semester must be integer"
            
            if data[field] < 1 or data[field] > 8:
                return "Semester must be between 1 and 8"
            

        elif field == "marks":

            if not isinstance(data[field],(int,float)) or isinstance(data[field],bool):
                return "Marks must be Numeric"
            
            if  data[field] < 0 or data[field] > 100:
                return "Marks must be between 0 and 100"
            

    return None

@student_bp.route("/students", methods=["GET"])
def get_all_students():

    page = request.args.get("page","1")
    per_page = request.args.get("per_page","10")

    try:
        page = int(page)
        per_page = int(per_page)
    except ValueError:
        return error_response("Page and per_page must be integers", 400)

    if page < 1:
        return error_response("Page must be at least 1", 400)
    
    if per_page < 1 or per_page > 100:
        return error_response("per_page must be between 1 and 100", 400)
    
    students = Student.query.paginate(page=page, per_page=per_page, error_out=False)

    student_list = [student_to_dict(student) for student in students.items]
    pagination_data = {
        "page":students.page, 
        "per_page":students.per_page, 
        "total":students.total, 
        "pages":students.pages, 
        "has_next":students.has_next, 
        "has_prev":students.has_prev
    }
    return success_response("Students retrieved successfully",{"students":student_list,"pagination":pagination_data},200)


@student_bp.route("/students", methods=["POST"])
def create_student():
    data = request.get_json(silent=True)

    error = validate_student_data(data)

    if error:
        if error == "Email already exists":
            return error_response(error,409)
        
        return error_response(error,400)
    
    student = Student(
        name = data["name"].strip(),
        email = data["email"].strip(),
        course = data["course"].strip(),
        semester = data["semester"],
        marks = data["marks"]
    )
    
    db.session.add(student)
    
    result = commit_changes()

    if result is not None:
        return result
    
    current_app.logger.info("Student created successfully")
    return success_response("Student created successfully",student_to_dict(student),201)


@student_bp.route("/students/<int:student_id>", methods=["PUT"])
def update_students(student_id):
    student = Student.query.get(student_id)
    
    if not student:
        return error_response("Student not found",404)
    data = request.get_json(silent=True)

    error = validate_student_data(data, student_id)

    if error:
        if error == "Email already exists":
            return error_response(error,409)
        
        return error_response(error,400)

    student.name = data["name"].strip()
    student.email = data["email"].strip()
    student.course = data["course"].strip()
    student.semester = data["semester"]
    student.marks = data["marks"]
    
    result = commit_changes()

    if result is not None:
        return result
    
    current_app.logger.info("Student updated successfully")

    return success_response("Student updated successfully",student_to_dict(student),200)


@student_bp.route("/students/<int:student_id>", methods=["PATCH"])
def patch_students(student_id):
    student = Student.query.get(student_id)

    if not student:
        return error_response("Student not found",404)
    
    data = request.get_json(silent=True)

    error = validate_patch_data(data, student_id)

    if error:

        if error == "Email already exists":
            return error_response(error,409)

        return error_response(error,400)
    
    for field in data:

        if field == "name":
            student.name = data[field].strip()

        elif field == "email":
            student.email = data[field].strip()

        elif field == "course":
            student.course = data[field].strip()

        elif field == "semester":
            student.semester = data[field]

        elif field == "marks":
            student.marks = data[field]           

    result = commit_changes()

    if result is not None:
        return result

    current_app.logger.info("Student partially updated successfully")

    return success_response("Student partially updated successfully",student_to_dict(student),200)


@student_bp.route("/students/<int:student_id>", methods=["DELETE"])
def delete_student(student_id):
    student = Student.query.get(student_id)

    if not student:
        return error_response("Student not found",404)
    
    db.session.delete(student)

    result = commit_changes()

    if result is not None:
        return result
    
    current_app.logger.info("Student deleted successfully")

    return success_response("Student deleted successfully",status_code=200)


@student_bp.route("/students/<int:student_id>",methods=["GET"])
def get_student(student_id):
    student = Student.query.get(student_id)

    if not student:
        return error_response("Student not found",404)

    return success_response("Student retrieved successfully",student_to_dict(student),200)

# @student_bp.route("/learn-query")
# def learn_query():
    
#     students = db.session.query(Student.name,Student.marks).filter(
#     Student.semester == 3
# ).one()
#     # for student in students:
#     #     print(student.email)
#     #     print(student.course)
#     return {
#         "students": [
#             {"email": student.name, "course": student.marks}
#             for student in students
#         ]
#     }

# @student_bp.route("/learn-count")
# def learn_count():
#     total_students = Student.query.filter_by(semester = 3).count()

#     return {
#         "total_students": total_students
#     }

# @student_bp.route("/learn-with-entities")
# def learn_with_entities():

#     query = Student.query.filter(Student.semester == 3)

#     students = query.with_entities(
#         Student.email,
#         Student.marks
#     ).all()

#     return {
#         "students": [
#             {"email": student.email, "marks": student.marks}
#             for student in students
#         ]
#     }