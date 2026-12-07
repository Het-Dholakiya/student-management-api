from flask import current_app
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from extensions import db

def error_response(message, status_code):
    return {
    "success": False,
    "status_code": status_code,
    "error": message
}, status_code

def commit_changes():
    try:
        db.session.commit()
        return None
    except IntegrityError:
        db.session.rollback()
        current_app.logger.warning("Database constraint violation")
        return error_response("Database constraint violation",409)
    except SQLAlchemyError:
        db.session.rollback()
        current_app.logger.exception("Database error occurred")
        return error_response("Database error",500)
    
def success_response(message=None, data=None, status_code=200):
    response = {
        "success" : True,
        "status_code" : status_code
    }

    if data is not None:
        response["data"] = data

    if message is not None:
        response["message"] = message

    return response, status_code
