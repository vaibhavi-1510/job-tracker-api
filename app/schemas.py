from datetime import date
from enum import Enum
from pydantic import BaseModel, Field, field_validator


class Status(str, Enum):
    applied='applied'
    interview='interview'
    rejected='rejected'
    offer='offer'


class SalaryRange(BaseModel):
    min_lpa : float = Field(gt=0)
    max_lpa : float = Field(gt=0)


class JobApplicationCreate(BaseModel):
    company : str = Field(max_length=100)
    role : str = Field(max_length=100)
    status : Status = Status.applied
    applied_date : date
    salary_range : SalaryRange | None = None
    notes : str | None = None

    @field_validator('applied_date')
    @classmethod
    def date_not_in_future(cls,v: date) -> date:
        if v > date.today():
            raise ValueError('applied_date cannot be in the future')
        return v


class JobApplicationResponse(BaseModel):
    id : int = Field(gt=0)
    company : str = Field(max_length=100)
    role : str = Field(max_length=100)
    status : Status = Status.applied
    applied_date : date
    salary_range : SalaryRange | None = None
    notes : str | None = None


class JobApplicationUpdate(BaseModel):
    company : str | None = Field(default=None,max_length=100)
    role : str | None  = Field(default=None,max_length=100)
    status : Status | None  = None
    applied_date : date | None = None
    salary_range : SalaryRange | None = None
    notes : str | None = None

    @field_validator("applied_date")
    @classmethod
    def date_not_in_future(cls, v: date | None) -> date | None:
        if v is not None and v > date.today():
            raise ValueError("applied_date cannot be in the future")
        return v