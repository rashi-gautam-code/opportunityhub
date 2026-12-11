from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, or_
from sqlalchemy.orm import Session

from .. import models, schemas
from ..database import get_db

router = APIRouter(prefix="/applications", tags=["Applications"])

# Which database order to use for each sort choice
SORT_ORDER = {
    "newest": models.Application.created_at.desc(),
    "oldest": models.Application.created_at.asc(),
    "company": func.lower(models.Application.company).asc(),
    "deadline": models.Application.deadline.asc().nulls_last(),
}

# Helper: find an application or return a 404 error
def get_application_or_404(application_id: int, db: Session) -> models.Application:
    application = db.get(models.Application, application_id)
    if application is None:
        raise HTTPException(status_code=404, detail="Application not found")
    return application


# CREATE
@router.post("/", response_model=schemas.ApplicationOut, status_code=201)
def create_application(data: schemas.ApplicationCreate, db: Session = Depends(get_db)):
    application = models.Application(**data.model_dump())
    db.add(application)      # stage the row
    db.commit()              # save it in PostgreSQL
    db.refresh(application)  # reload it to get id and created_at
    return application


# READ ALL (filters, search, pagination)
@router.get("/", response_model=list[schemas.ApplicationOut])
def list_applications(
    status: schemas.Status | None = None,
    opportunity_type: schemas.OpportunityType | None = None,
    search: str | None = None,
    sort: schemas.SortOption = schemas.SortOption.newest,
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    query = db.query(models.Application)

    if status:
        query = query.filter(models.Application.status == status.value)
    if opportunity_type:
        query = query.filter(models.Application.opportunity_type == opportunity_type.value)
    if search:
        pattern = f"%{search}%"
        query = query.filter(
            or_(
                models.Application.company.ilike(pattern),
                models.Application.role.ilike(pattern),
            )
        )

    return (
       query.order_by(SORT_ORDER[sort.value])
        .offset(skip)
        .limit(limit)
        .all()
    )


# STATS: must be ABOVE /{application_id}
@router.get("/stats")
def get_stats(db: Session = Depends(get_db)):
    rows = (
        db.query(models.Application.status, func.count(models.Application.id))
        .group_by(models.Application.status)
        .all()
    )
    by_status = {s.value: 0 for s in schemas.Status}
    for status_name, count in rows:
        by_status[status_name] = count

    total = sum(by_status.values())
    responded = by_status["interview"] + by_status["offer"] + by_status["rejected"]
    response_rate = round(responded / total * 100, 1) if total else 0.0

    return {"total": total, "by_status": by_status, "response_rate_percent": response_rate}


# READ ONE
@router.get("/{application_id}", response_model=schemas.ApplicationOut)
def get_application(application_id: int, db: Session = Depends(get_db)):
    return get_application_or_404(application_id, db)


# UPDATE (only the fields you send)
@router.patch("/{application_id}", response_model=schemas.ApplicationOut)
def update_application(
    application_id: int, data: schemas.ApplicationUpdate, db: Session = Depends(get_db)
):
    application = get_application_or_404(application_id, db)
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(application, field, value)
    db.commit()
    db.refresh(application)
    return application


# DELETE
@router.delete("/{application_id}", status_code=204)
def delete_application(application_id: int, db: Session = Depends(get_db)):
    application = get_application_or_404(application_id, db)
    db.delete(application)
    db.commit()