from pydantic import BaseModel, Field
from typing import Optional, List, Dict
from datetime import date, datetime


class IndustryStatsResponse(BaseModel):
    """Schema for industry statistics response"""

    industry: str
    location: Optional[str] = None
    date: date
    total_jobs: int
    new_jobs_today: int
    active_jobs: int
    expired_jobs: int
    avg_salary: Optional[float] = None
    median_salary: Optional[float] = None
    min_salary: Optional[float] = None
    max_salary: Optional[float] = None
    fulltime_count: int = 0
    parttime_count: int = 0
    contract_count: int = 0
    temporary_count: int = 0

    class Config:
        from_attributes = True


class DailyJobsResponse(BaseModel):
    """Schema for daily jobs statistics"""

    date: date
    total_new_jobs: int
    jobs_by_industry: Dict[str, int]
    jobs_by_type: Dict[str, int]
    top_companies: List[Dict[str, int]]


class TopIndustriesResponse(BaseModel):
    """Schema for top industries by job count"""

    date: date
    industries: List[Dict[str, any]]
    total_jobs: int


class JobTrendResponse(BaseModel):
    """Schema for job trend data"""

    start_date: date
    end_date: date
    industry: Optional[str] = None
    location: Optional[str] = None
    daily_counts: List[Dict[str, any]]
    total_jobs: int
    avg_daily_jobs: float
