# OpportunityHub: Internship & Job Tracker

A full-stack web app to track internship and job applications: add them, update their status as you move through interviews, and see your progress at a glance.

Built with **FastAPI, SQLAlchemy 2.0, PostgreSQL, Pydantic v2** and a **plain JavaScript** frontend (no framework).

![Dashboard](docs/dashboard.png)

## Features

- **Dashboard**: live stat cards for total applications, applied, interviews, offers and response rate.
- **Add, edit and delete** applications from a form in the browser (full CRUD).
- **Quick status change**: a dropdown on each card moves an application from *wishlist* to *applied*, *interview*, *offer* or *rejected*.
- **Search and filters**: search by company or role, filter by status and by type (internship / job).
- **Colour-coded status badges** so you can see where each application stands.
- **Validation**: Pydantic checks every input, and the form shows the error messages.
- **Safe rendering**: user data is shown with `textContent`, and only `http(s)` links are made clickable.
- **Responsive layout** that also works on phones.

## Tech stack

| Layer | Technology |
|---|---|
| API | FastAPI, routers (`APIRouter`), dependency injection (`Depends`) |
| Validation | Pydantic v2 (`Field`, `Enum`) |
| Database | PostgreSQL, SQLAlchemy 2.0 ORM with typed `Mapped[...]` models |
| Config | `python-dotenv`, secrets kept out of the code |
| Frontend | HTML, CSS (grid, flexbox, custom properties), vanilla JS (`fetch`, building the page with DOM methods) |

## API

Interactive docs: **`/docs`** (Swagger UI, generated automatically by FastAPI).

| Method | Endpoint | Description |
|---|---|---|
| POST | `/applications/` | Add an application |
| GET | `/applications/` | List applications (filters: `status`, `opportunity_type`, `search`, `skip`, `limit`) |
| GET | `/applications/stats` | Totals, count per status and response rate |
| GET | `/applications/{id}` | Get one application |
| PATCH | `/applications/{id}` | Update only the fields you send |
| DELETE | `/applications/{id}` | Delete an application |

## Run it locally

```bash
git clone https://github.com/rashi-gautam-code/opportunityhub.git
cd opportunityhub
python -m venv venv
venv\Scripts\activate          # Windows  (macOS/Linux: source venv/bin/activate)
pip install -r requirements.txt

copy .env.example .env         # macOS/Linux: cp .env.example .env
```

Create a PostgreSQL database, put its details in `.env`, then run:

```bash
uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000 for the app, or http://127.0.0.1:8000/docs for the API docs.

## Project structure

```
opportunityhub/
├── app/
│   ├── main.py              # creates the app, serves the frontend
│   ├── database.py          # PostgreSQL connection and sessions
│   ├── models.py            # the job_applications table
│   ├── schemas.py           # Pydantic validation
│   └── routers/
│       └── applications.py  # all /applications endpoints
├── static/
│   ├── index.html           # page layout
│   ├── style.css            # design
│   └── app.js               # talks to the API and updates the page
├── docs/                    # screenshots
├── requirements.txt
└── .env.example             # template for your database settings
```
