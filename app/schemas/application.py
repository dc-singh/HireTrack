from datetime import datetime, date
from enum import Enum
from pydantic import BaseModel, ConfigDict, Field, model_validator



class ApplicationStatus(str, Enum):
    applied = "applied"
    screening = "screening"
    interview = "interview"
    offer = "offer"
    rejected = "rejected"

class ApplicationCreate(BaseModel):
    company_name: str = Field(min_length=1, max_length=120)
    role_title: str = Field(min_length=1, max_length=120)
    source: str = Field(default="Other", max_length=50)
    applied_on: date
    notes: str | None = Field(default=None, max_length=500)


class ApplicationUpdate(BaseModel):
    company_name: str | None = Field(default=None, min_length=1, max_length=120)
    role_title: str | None = Field(default=None, min_length=1, max_length=120)
    source: str | None = Field(default=None, max_length=50)
    applied_on: date | None = None
    status: ApplicationStatus | None = None
    notes: str | None = Field(default=None, max_length=500)

    @model_validator(mode="after")
    def require_at_least_one_field(self):
        if not self.model_fields_set:
            raise ValueError("At least one field must be provided")
        return self

class ApplicationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    company_name: str
    role_title: str
    source: str
    status: str
    applied_on: date
    notes: str | None
    created_at: datetime

class StatusChangeOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    from_status: str | None
    to_status: str
    changed_at: datetime