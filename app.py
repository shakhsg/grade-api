"""
Student Grade Management REST API
Author: Shukhrat Mirzaev
Description: A RESTful API for managing students, courses, and grades using Flask.
"""

import re
from flask import Flask, jsonify, request
from datetime import datetime

app = Flask(__name__)

# ─── In-memory database ───────────────────────────────────────────────────────

students = {}
courses = {}
grades = {}

student_id_counter = 1
course_id_counter = 1
grade_id_counter = 1

# ─── Helper functions ─────────────────────────────────────────────────────────

def success(data, status=200):
    return jsonify({"success": True, "data": data}), status

def error(message, status=400):
    return jsonify({"success": False, "error": message}), status

def timestamp():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def get_letter_grade(score):
    if score >= 90: return "A"
    if score >= 80: return "B"
    if score >= 70: return "C"
    if score >= 60: return "D"
    return "F"

def is_valid_email(email):
    return bool(re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email))

# ─── Error handlers ───────────────────────────────────────────────────────────

@app.errorhandler(404)
def not_found(_):
    return error("Endpoint not found", 404)

@app.errorhandler(405)
def method_not_allowed(_):
    return error("Method not allowed", 405)

# ─── ROOT ─────────────────────────────────────────────────────────────────────

@app.route("/")
def index():
    return jsonify({
        "name": "Student Grade Management API",
        "author": "Shukhrat Mirzaev",
        "version": "1.0.0",
        "endpoints": {
            "students": "/api/students",
            "courses": "/api/courses",
            "grades": "/api/grades",
            "student_grades": "/api/students/<id>/grades",
            "student_average": "/api/students/<id>/average"
        }
    })

# ─── STUDENTS ─────────────────────────────────────────────────────────────────

@app.route("/api/students", methods=["GET"])
def get_students():
    return success(list(students.values()))

@app.route("/api/students/<int:sid>", methods=["GET"])
def get_student(sid):
    student = students.get(sid)
    if not student:
        return error(f"Student with id {sid} not found", 404)
    return success(student)

@app.route("/api/students", methods=["POST"])
def create_student():
    global student_id_counter
    data = request.get_json()
    if not data:
        return error("Request body is required")
    name = data.get("name", "").strip()
    email = data.get("email", "").strip()
    if not name:
        return error("'name' field is required")
    if not email:
        return error("'email' field is required")
    if not is_valid_email(email):
        return error("'email' must be a valid email address")
    for s in students.values():
        if s["email"] == email:
            return error("A student with this email already exists", 409)
    student = {
        "id": student_id_counter,
        "name": name,
        "email": email,
        "created_at": timestamp()
    }
    students[student_id_counter] = student
    student_id_counter += 1
    return success(student, 201)

@app.route("/api/students/<int:sid>", methods=["PUT"])
def update_student(sid):
    student = students.get(sid)
    if not student:
        return error(f"Student with id {sid} not found", 404)
    data = request.get_json()
    if not data:
        return error("Request body is required")
    if "name" in data:
        name = data["name"].strip()
        if not name:
            return error("'name' cannot be empty")
        student["name"] = name
        for g in grades.values():
            if g["student_id"] == sid:
                g["student_name"] = name
    if "email" in data:
        email = data["email"].strip()
        if not email:
            return error("'email' cannot be empty")
        if not is_valid_email(email):
            return error("'email' must be a valid email address")
        for s in students.values():
            if s["email"] == email and s["id"] != sid:
                return error("A student with this email already exists", 409)
        student["email"] = email
    student["updated_at"] = timestamp()
    return success(student)

@app.route("/api/students/<int:sid>", methods=["DELETE"])
def delete_student(sid):
    student = students.pop(sid, None)
    if not student:
        return error(f"Student with id {sid} not found", 404)
    for gid in [gid for gid, g in grades.items() if g["student_id"] == sid]:
        grades.pop(gid)
    return success({"message": f"Student '{student['name']}' deleted successfully"})

# ─── COURSES ──────────────────────────────────────────────────────────────────

@app.route("/api/courses", methods=["GET"])
def get_courses():
    return success(list(courses.values()))

@app.route("/api/courses/<int:cid>", methods=["GET"])
def get_course(cid):
    course = courses.get(cid)
    if not course:
        return error(f"Course with id {cid} not found", 404)
    return success(course)

@app.route("/api/courses", methods=["POST"])
def create_course():
    global course_id_counter
    data = request.get_json()
    if not data:
        return error("Request body is required")
    name = data.get("name", "").strip()
    code = data.get("code", "").strip().upper()
    if not name:
        return error("'name' field is required")
    if not code:
        return error("'code' field is required")
    for c in courses.values():
        if c["code"] == code:
            return error("A course with this code already exists", 409)
    course = {
        "id": course_id_counter,
        "name": name,
        "code": code,
        "created_at": timestamp()
    }
    courses[course_id_counter] = course
    course_id_counter += 1
    return success(course, 201)

@app.route("/api/courses/<int:cid>", methods=["PUT"])
def update_course(cid):
    course = courses.get(cid)
    if not course:
        return error(f"Course with id {cid} not found", 404)
    data = request.get_json()
    if not data:
        return error("Request body is required")
    if "name" in data:
        name = data["name"].strip()
        if not name:
            return error("'name' cannot be empty")
        course["name"] = name
        for g in grades.values():
            if g["course_id"] == cid:
                g["course_name"] = name
    if "code" in data:
        code = data["code"].strip().upper()
        if not code:
            return error("'code' cannot be empty")
        for c in courses.values():
            if c["code"] == code and c["id"] != cid:
                return error("A course with this code already exists", 409)
        course["code"] = code
    course["updated_at"] = timestamp()
    return success(course)

@app.route("/api/courses/<int:cid>", methods=["DELETE"])
def delete_course(cid):
    course = courses.pop(cid, None)
    if not course:
        return error(f"Course with id {cid} not found", 404)
    for gid in [gid for gid, g in grades.items() if g["course_id"] == cid]:
        grades.pop(gid)
    return success({"message": f"Course '{course['name']}' deleted successfully"})

# ─── GRADES ───────────────────────────────────────────────────────────────────

@app.route("/api/grades", methods=["GET"])
def get_grades():
    return success(list(grades.values()))

@app.route("/api/grades/<int:gid>", methods=["GET"])
def get_grade(gid):
    grade = grades.get(gid)
    if not grade:
        return error(f"Grade with id {gid} not found", 404)
    return success(grade)

@app.route("/api/grades", methods=["POST"])
def create_grade():
    global grade_id_counter
    data = request.get_json()
    if not data:
        return error("Request body is required")
    student_id = data.get("student_id")
    course_id = data.get("course_id")
    score = data.get("score")
    if student_id is None:
        return error("'student_id' is required")
    if course_id is None:
        return error("'course_id' is required")
    if score is None:
        return error("'score' is required")
    if not isinstance(score, (int, float)) or not (0 <= score <= 100):
        return error("'score' must be a number between 0 and 100")
    if not students.get(student_id):
        return error(f"Student with id {student_id} not found", 404)
    if not courses.get(course_id):
        return error(f"Course with id {course_id} not found", 404)
    for g in grades.values():
        if g["student_id"] == student_id and g["course_id"] == course_id:
            return error("A grade for this student and course already exists", 409)
    grade = {
        "id": grade_id_counter,
        "student_id": student_id,
        "student_name": students[student_id]["name"],
        "course_id": course_id,
        "course_name": courses[course_id]["name"],
        "score": score,
        "letter": get_letter_grade(score),
        "created_at": timestamp()
    }
    grades[grade_id_counter] = grade
    grade_id_counter += 1
    return success(grade, 201)

@app.route("/api/grades/<int:gid>", methods=["PUT"])
def update_grade(gid):
    grade = grades.get(gid)
    if not grade:
        return error(f"Grade with id {gid} not found", 404)
    data = request.get_json()
    if not data:
        return error("Request body is required")
    if "score" in data:
        score = data["score"]
        if not isinstance(score, (int, float)) or not (0 <= score <= 100):
            return error("'score' must be a number between 0 and 100")
        grade["score"] = score
        grade["letter"] = get_letter_grade(score)
    grade["updated_at"] = timestamp()
    return success(grade)

@app.route("/api/grades/<int:gid>", methods=["DELETE"])
def delete_grade(gid):
    grade = grades.pop(gid, None)
    if not grade:
        return error(f"Grade with id {gid} not found", 404)
    return success({"message": "Grade deleted successfully"})

# ─── STUDENT GRADES & AVERAGE ─────────────────────────────────────────────────

@app.route("/api/students/<int:sid>/grades", methods=["GET"])
def get_student_grades(sid):
    if not students.get(sid):
        return error(f"Student with id {sid} not found", 404)
    student_grades = [g for g in grades.values() if g["student_id"] == sid]
    return success(student_grades)

@app.route("/api/students/<int:sid>/average", methods=["GET"])
def get_student_average(sid):
    student = students.get(sid)
    if not student:
        return error(f"Student with id {sid} not found", 404)
    student_grades = [g for g in grades.values() if g["student_id"] == sid]
    if not student_grades:
        return success({"student": student["name"], "average": None, "message": "No grades yet"})
    avg = sum(g["score"] for g in student_grades) / len(student_grades)
    return success({
        "student": student["name"],
        "average": round(avg, 2),
        "letter": get_letter_grade(avg),
        "total_courses": len(student_grades)
    })

# ─── Run ──────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    app.run(debug=True, port=5001)
