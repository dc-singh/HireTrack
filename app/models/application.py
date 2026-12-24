from datetime import Datetime, Date
from app.database.db import Base
from sqlalchemy import DATE, DATETIME, String, ForeignKey, func
from sqlalchemy.orm import mapped_column, Mapped


class Application(Base):
    __tablename__ = "applications"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    company_name: Mapped[str] = mapped_column(String(120))
    role_title: Mapped[str] = mapped_column(String(120))
    source: Mapped[str] = mapped_column(String(120), default="others")
    status: Mapped[str] = mapped_column(String(120), default="applied")
    applied_on: Mapped[Date] = mapped_column(Date)
    notes: Mapped[str | None] = mapped_column(String(500), nullable=True)
    created_at: Mapped[Datetime] = mapped_column(Datetime(timezone=True), server_default=func.now())
    