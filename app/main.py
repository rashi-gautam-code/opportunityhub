from pathlib import Path                              # NEW

from fastapi import FastAPI
from fastapi.responses import FileResponse            # NEW
from fastapi.staticfiles import StaticFiles           # NEW

from . import models  # importing models registers the table with Base
from .database import Base, engine
from .routers import applications

# Creates the job_applications table if it doesn't exist
Base.metadata.create_all(bind=engine)

# NEW: the full path to the "static" folder (one level above "app")
STATIC_DIR = Path(__file__).resolve().parent.parent / "static"

app = FastAPI(
    title="OpportunityHub API",
    description="Track your internship and job applications in one place.",
    version="1.0.0",
)

app.include_router(applications.router)

# NEW: any file in "static" can be opened at /static/<file name>
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


# NEW: the home page now sends index.html instead of a JSON message
@app.get("/", include_in_schema=False)
def home():
    return FileResponse(STATIC_DIR / "index.html")