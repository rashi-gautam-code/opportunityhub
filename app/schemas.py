from datetime import date, datetime
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field


# An Enum is a fixed list of allowed values
class OpportunityType(str, Enum):
    internship = "internship"
    job = "job"


class Status(str, Enum):
    wishlist = "wishlist"
    applied = "applied"
    interview = "interview"
    offer = "offer"
    rejected = "rejected"

class SortOption(str, Enum):
    newest = "newest"
    oldest = "oldest"
    company = "company"
    deadline = "deadline"


# Shared fields
class ApplicationBase(BaseModel):
    model_config = ConfigDict(use_enum_values=True)  # store "applied", not Status.applied

    company: str = Field(min_length=1, max_length=100)
    role: str = Field(min_length=1, max_length=100)
    opportunity_type: OpportunityType
    status: Status = Status.wishlist
    location: str | None = None
    job_link: str | None = None
    applied_date: date | None = None
    deadline: date | None = None
    notes: str | None = None


# Data sent when creating
class ApplicationCreate(ApplicationBase):
    pass


# Data sent when updating (everything optional, so you can change one field)
class ApplicationUpdate(BaseModel):
    model_config = ConfigDict(use_enum_values=True)

    company: str | None = Field(default=None, min_length=1, max_length=100)
    role: str | None = Field(default=None, min_length=1, max_length=100)
    opportunity_type: OpportunityType | None = None
    status: Status | None = None
    location: str | None = None
    job_link: str | None = None
    applied_date: date | None = None
    deadline: date | None = None
    notes: str | None = None


# Data sent back to the user (includes id and created_at)
class ApplicationOut(ApplicationBase):
    model_config = ConfigDict(from_attributes=True, use_enum_values=True)

    id: int
    created_at: datetime