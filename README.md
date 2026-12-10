# OpportunityHub – Internship & Job Tracker API

A REST API built with FastAPI and PostgreSQL to track internship and job applications.

## Features
- Create, view, update and delete applications (CRUD)
- Filter by status / type, search by company or role
- Pagination
- Statistics: total, count per status, response rate
- Automatic input validation and interactive docs

## Tech Stack
Python · FastAPI · PostgreSQL · SQLAlchemy · Pydantic

## Run Locally
```bash
git clone https://github.com/<your-username>/opportunityhub.git
cd opportunityhub
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```
Copy `.env.example` to `.env` and fill in your PostgreSQL details, then:
```bash
uvicorn app.main:app --reload
```
Open http://127.0.0.1:8000/docs

## API Endpoints
| Method | Endpoint | Description |
|---|---|---|
| POST | /applications | Add an application |
| GET | /applications | List (filters: status, opportunity_type, search, skip, limit) |
| GET | /applications/stats | Statistics |
| GET | /applications/{id} | Get one |
| PATCH | /applications/{id} | Update |
| DELETE | /applications/{id} | Delete |