# Student Grade Management REST API

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python)](https://python.org)
[![Flask](https://img.shields.io/badge/Flask-3.0%2B-000000?logo=flask)](https://flask.palletsprojects.com)
[![License: MIT](https://img.shields.io/badge/License-MIT-green)](LICENSE)
[![CI](https://github.com/shakhsg/grade-api/actions/workflows/ci.yml/badge.svg)](https://github.com/shakhsg/grade-api/actions)

A RESTful API built with Python and Flask for managing students, courses, and grades. Supports full CRUD operations with input validation and structured JSON responses.

**Author:** Shukhrat Mirzaev  
**Language:** Python 3  
**Framework:** Flask  
**Skills:** REST API · Flask · JSON · OOP · Input Validation · Error Handling

---

## Features

- Full CRUD for Students, Courses, and Grades
- Input validation with clear error messages
- Structured JSON responses for all endpoints
- Letter grade calculation (A/B/C/D/F)
- Student average grade endpoint
- Duplicate email and course code prevention

---

## Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/grade-api.git
cd grade-api

# Install dependencies
pip install -r requirements.txt

# Run the server
python3 app.py
```

Server runs at: `http://localhost:5000`

---

## API Endpoints

### Students

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/students` | Get all students |
| GET | `/api/students/<id>` | Get student by ID |
| POST | `/api/students` | Create new student |
| PUT | `/api/students/<id>` | Update student |
| DELETE | `/api/students/<id>` | Delete student |
| GET | `/api/students/<id>/grades` | Get all grades for a student |
| GET | `/api/students/<id>/average` | Get student's average grade |

### Courses

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/courses` | Get all courses |
| GET | `/api/courses/<id>` | Get course by ID |
| POST | `/api/courses` | Create new course |
| PUT | `/api/courses/<id>` | Update course |
| DELETE | `/api/courses/<id>` | Delete course |

### Grades

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/grades` | Get all grades |
| GET | `/api/grades/<id>` | Get grade by ID |
| POST | `/api/grades` | Assign grade to student |
| PUT | `/api/grades/<id>` | Update grade |
| DELETE | `/api/grades/<id>` | Delete grade |

---

## Example Usage

### Create a student
```bash
curl -X POST http://localhost:5000/api/students \
  -H "Content-Type: application/json" \
  -d '{"name": "Shukhrat Mirzaev", "email": "shukhrat@email.com"}'
```

### Create a course
```bash
curl -X POST http://localhost:5000/api/courses \
  -H "Content-Type: application/json" \
  -d '{"name": "Python Programming", "code": "CS101"}'
```

### Assign a grade
```bash
curl -X POST http://localhost:5000/api/grades \
  -H "Content-Type: application/json" \
  -d '{"student_id": 1, "course_id": 1, "score": 92}'
```

### Get student average
```bash
curl http://localhost:5000/api/students/1/average
```

---

## Response Format

All responses follow this structure:

```json
{
  "success": true,
  "data": { ... }
}
```

Error responses:
```json
{
  "success": false,
  "error": "Error message here"
}
```

---

## Tech Stack

- `Flask` — web framework
- `JSON` — data format
- `datetime` — timestamps