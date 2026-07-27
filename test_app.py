"""Tests for the Student Grade Management REST API."""

import json
import pytest
from app import app


@pytest.fixture
def client():
    """Create a Flask test client with empty in‑memory databases."""
    app.config["TESTING"] = True
    with app.test_client() as client:
        # Reset in‑memory stores before each test
        import app as app_module

        app_module.students.clear()
        app_module.courses.clear()
        app_module.grades.clear()
        app_module.student_id_counter = 1
        app_module.course_id_counter = 1
        app_module.grade_id_counter = 1
        yield client


# ─── Helpers ────────────────────────────────────────────────────────────


def _create_student(client, name="Ali Valiyev", email="ali@example.com"):
    return client.post(
        "/api/students",
        data=json.dumps({"name": name, "email": email}),
        content_type="application/json",
    )


def _create_course(client, name="Python 101", code="CS101"):
    return client.post(
        "/api/courses",
        data=json.dumps({"name": name, "code": code}),
        content_type="application/json",
    )


# ─── Root ───────────────────────────────────────────────────────────────


def test_root_returns_api_info(client):
    resp = client.get("/")
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["name"] == "Student Grade Management API"
    assert data["author"] == "Shukhrat Mirzaev"


# ─── Students ───────────────────────────────────────────────────────────


class TestStudents:
    def test_get_empty_students(self, client):
        resp = client.get("/api/students")
        assert resp.status_code == 200
        assert resp.get_json()["data"] == []

    def test_create_student(self, client):
        resp = _create_student(client)
        assert resp.status_code == 201
        data = resp.get_json()["data"]
        assert data["name"] == "Ali Valiyev"
        assert data["email"] == "ali@example.com"
        assert "id" in data

    def test_get_single_student(self, client):
        created = _create_student(client).get_json()["data"]
        sid = created["id"]
        resp = client.get(f"/api/students/{sid}")
        assert resp.status_code == 200
        assert resp.get_json()["data"]["name"] == "Ali Valiyev"

    def test_get_student_not_found(self, client):
        resp = client.get("/api/students/999")
        assert resp.status_code == 404
        assert resp.get_json()["success"] is False

    def test_create_student_missing_name(self, client):
        resp = client.post(
            "/api/students",
            data=json.dumps({"email": "x@x.com"}),
            content_type="application/json",
        )
        assert resp.status_code == 400

    def test_create_student_invalid_email(self, client):
        resp = client.post(
            "/api/students",
            data=json.dumps({"name": "X", "email": "not-an-email"}),
            content_type="application/json",
        )
        assert resp.status_code == 400

    def test_create_student_duplicate_email(self, client):
        _create_student(client, email="dup@example.com")
        resp = _create_student(client, name="Other", email="dup@example.com")
        assert resp.status_code == 409

    def test_update_student(self, client):
        created = _create_student(client).get_json()["data"]
        sid = created["id"]
        resp = client.put(
            f"/api/students/{sid}",
            data=json.dumps({"name": "Updated Name"}),
            content_type="application/json",
        )
        assert resp.status_code == 200
        assert resp.get_json()["data"]["name"] == "Updated Name"

    def test_delete_student(self, client):
        created = _create_student(client).get_json()["data"]
        sid = created["id"]
        resp = client.delete(f"/api/students/{sid}")
        assert resp.status_code == 200
        # Verify gone
        assert client.get(f"/api/students/{sid}").status_code == 404


# ─── Courses ─────────────────────────────────────────────────────────────


class TestCourses:
    def test_create_course(self, client):
        resp = _create_course(client)
        assert resp.status_code == 201
        assert resp.get_json()["data"]["code"] == "CS101"

    def test_duplicate_course_code(self, client):
        _create_course(client, code="CS101")
        resp = _create_course(client, name="Other", code="CS101")
        assert resp.status_code == 409


# ─── Grades ──────────────────────────────────────────────────────────────


class TestGrades:
    def test_create_grade(self, client):
        student = _create_student(client).get_json()["data"]
        course = _create_course(client).get_json()["data"]
        resp = client.post(
            "/api/grades",
            data=json.dumps(
                {"student_id": student["id"], "course_id": course["id"], "score": 85}
            ),
            content_type="application/json",
        )
        assert resp.status_code == 201
        data = resp.get_json()["data"]
        assert data["score"] == 85
        assert data["letter"] == "B"

    def test_grade_letter_a(self, client):
        student = _create_student(client).get_json()["data"]
        course = _create_course(client).get_json()["data"]
        resp = client.post(
            "/api/grades",
            data=json.dumps(
                {"student_id": student["id"], "course_id": course["id"], "score": 95}
            ),
            content_type="application/json",
        )
        assert resp.get_json()["data"]["letter"] == "A"

    def test_grade_letter_f(self, client):
        student = _create_student(client).get_json()["data"]
        course = _create_course(client).get_json()["data"]
        resp = client.post(
            "/api/grades",
            data=json.dumps(
                {"student_id": student["id"], "course_id": course["id"], "score": 45}
            ),
            content_type="application/json",
        )
        assert resp.get_json()["data"]["letter"] == "F"

    def test_invalid_score(self, client):
        student = _create_student(client).get_json()["data"]
        course = _create_course(client).get_json()["data"]
        resp = client.post(
            "/api/grades",
            data=json.dumps(
                {"student_id": student["id"], "course_id": course["id"], "score": 150}
            ),
            content_type="application/json",
        )
        assert resp.status_code == 400

    def test_student_average(self, client):
        student = _create_student(client).get_json()["data"]
        course = _create_course(client).get_json()["data"]
        # Add two grades
        for score in (80, 90):
            client.post(
                "/api/grades",
                data=json.dumps(
                    {
                        "student_id": student["id"],
                        "course_id": course["id"],
                        "score": score,
                    }
                ),
                content_type="application/json",
            )
        # Second course
        course2 = _create_course(client, name="Math", code="MA101").get_json()["data"]
        client.post(
            "/api/grades",
            data=json.dumps(
                {
                    "student_id": student["id"],
                    "course_id": course2["id"],
                    "score": 100,
                }
            ),
            content_type="application/json",
        )
        resp = client.get(f"/api/students/{student['id']}/average")
        assert resp.status_code == 200
        data = resp.get_json()["data"]
        assert data["average"] == 90.0
        assert data["letter"] == "A"