from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class JobBase(BaseModel):
    """Base job schema"""

    title: str
    company: str
    location: str
    description: Optional[str] = None
    job_type: Optional[str] = None
    category: Optional[str] = None
    industry: Optional[str] = None


class JobCreate(JobBase):
    """Schema for creating a job"""

    job_key: str
    country: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    salary_min: Optional[float] = None
    salary_max: Optional[float] = None
    salary_currency: str = "USD"
    experience_level: Optional[str] = None
    source_url: Optional[str] = None
    indeed_url: Optional[str] = None
    sponsored: bool = False
    requirements: Optional[List[str]] = None
    benefits: Optional[List[str]] = None
    skills: Optional[List[str]] = None
    posted_date: Optional[datetime] = None
    expires_date: Optional[datetime] = None


class JobResponse(JobBase):
    """Schema for job response"""

    id: int
    job_key: str
    country: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    salary_min: Optional[float] = None
    salary_max: Optional[float] = None
    salary_currency: Optional[str] = None
    experience_level: Optional[str] = None
    source_url: Optional[str] = None
    indeed_url: Optional[str] = None
    sponsored: bool = False
    requirements: Optional[List[str]] = None
    benefits: Optional[List[str]] = None
    skills: Optional[List[str]] = None
    posted_date: Optional[datetime] = None
    expires_date: Optional[datetime] = None
    collected_date: datetime
    updated_date: Optional[datetime] = None
    is_active: bool = True

    class Config:
        from_attributes = True


class JobSearch(BaseModel):
    """Schema for job search parameters"""

    query: Optional[str] = Field(None, description="Search query (job title, keywords)")
    location: Optional[str] = Field(None, description="Location (city, state, or country)")
    industry: Optional[str] = Field(None, description="Industry/category filter")
    job_type: Optional[str] = Field(None, description="Job type (Full-time, Part-time, etc.)")
    salary_min: Optional[float] = Field(None, description="Minimum salary")
    experience_level: Optional[str] = Field(None, description="Experience level")
    days_ago: Optional[int] = Field(None, description="Posted within last N days")
    limit: int = Field(100, ge=1, le=1000, description="Number of results to return")
    offset: int = Field(0, ge=0, description="Number of results to skip")
