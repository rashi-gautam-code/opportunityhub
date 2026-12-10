from fastapi import FastAPI

from . import models  # importing models registers the table with Base
from .database import Base, engine
from .routers import applications

# Creates the job_applications table in the rashi database if it doesn't exist
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="OpportunityHub API",
    description="Track your internship and job applications in one place.",
    version="1.0.0",
)

app.include_router(applications.router)


@app.get("/", tags=["Root"])
def root():
    return {"message": "Welcome to OpportunityHub API", "docs": "/docs"}