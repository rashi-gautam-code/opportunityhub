from datetime import date, datetime

from sqlalchemy import Date, DateTime, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from .database import Base


class Application(Base):
    __tablename__ = "job_applications"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    company: Mapped[str] = mapped_column(String(100), index=True)
    role: Mapped[str] = mapped_column(String(100))
    opportunity_type: Mapped[str] = mapped_column(String(20))   # "internship" or "job"
    status: Mapped[str] = mapped_column(String(20), default="wishlist")
    location: Mapped[str | None] = mapped_column(String(100))
    job_link: Mapped[str | None] = mapped_column(String(300))
    applied_date: Mapped[date | None] = mapped_column(Date)
    deadline: Mapped[date | None] = mapped_column(Date)   
    notes: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())