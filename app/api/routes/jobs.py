from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional

from app.api.dependencies import get_db
from app.schemas.job import JobResponse, JobSearch
from app.services.job_collector import JobCollector
from app.services.analytics import AnalyticsService

router = APIRouter(prefix="/jobs", tags=["jobs"])


@router.post("/collect/daily")
async def collect_daily_jobs(
    location: Optional[str] = None,
    industry: Optional[str] = None,
    db: Session = Depends(get_db),
):
    """
    Collect jobs posted in the last 24 hours

    - **location**: Optional location filter
    - **industry**: Optional industry filter
    """
    collector = JobCollector(db)
    try:
        result = await collector.collect_daily_jobs(location=location, industry=industry)
        return {
            "status": "success",
            "message": "Daily jobs collected successfully",
            "data": result,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error collecting jobs: {str(e)}")


@router.post("/collect/industry/{industry}")
async def collect_industry_jobs(
    industry: str,
    location: Optional[str] = None,
    max_results: int = Query(500, ge=1, le=1000),
    db: Session = Depends(get_db),
):
    """
    Collect jobs for a specific industry

    - **industry**: Industry/category name
    - **location**: Optional location filter
    - **max_results**: Maximum number of jobs to collect (1-1000)
    """
    collector = JobCollector(db)
    try:
        result = await collector.collect_industry_jobs(
            industry=industry, location=location, max_results=max_results
        )
        return {
            "status": "success",
            "message": f"Jobs for {industry} collected successfully",
            "data": result,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error collecting jobs: {str(e)}")


@router.get("/search", response_model=List[JobResponse])
async def search_jobs(
    query: Optional[str] = None,
    location: Optional[str] = None,
    industry: Optional[str] = None,
    job_type: Optional[str] = None,
    salary_min: Optional[float] = None,
    experience_level: Optional[str] = None,
    days_ago: Optional[int] = None,
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
):
    """
    Search for jobs with various filters

    - **query**: Search query (job title, keywords)
    - **location**: Location filter
    - **industry**: Industry/category filter
    - **job_type**: Job type (Full-time, Part-time, Contract, etc.)
    - **salary_min**: Minimum salary
    - **experience_level**: Experience level (Entry, Mid, Senior, etc.)
    - **days_ago**: Only show jobs from last N days
    - **limit**: Number of results to return (1-1000)
    - **offset**: Number of results to skip for pagination
    """
    analytics = AnalyticsService(db)
    try:
        jobs = analytics.search_jobs(
            query=query,
            location=location,
            industry=industry,
            job_type=job_type,
            salary_min=salary_min,
            experience_level=experience_level,
            days_ago=days_ago,
            limit=limit,
            offset=offset,
        )
        return jobs
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error searching jobs: {str(e)}")


@router.get("/{job_id}", response_model=JobResponse)
async def get_job(job_id: int, db: Session = Depends(get_db)):
    """
    Get a specific job by ID

    - **job_id**: Job ID
    """
    from app.models.job import Job

    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job
