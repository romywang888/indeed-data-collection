from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional
from datetime import date

from app.api.dependencies import get_db
from app.schemas.analytics import (
    DailyJobsResponse,
    TopIndustriesResponse,
    JobTrendResponse,
    IndustryStatsResponse,
)
from app.services.analytics import AnalyticsService
from app.services.job_collector import JobCollector

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/daily", response_model=DailyJobsResponse)
async def get_daily_jobs_stats(
    target_date: Optional[date] = None,
    db: Session = Depends(get_db),
):
    """
    Get statistics for jobs posted on a specific date

    - **target_date**: Date to analyze (defaults to today, format: YYYY-MM-DD)
    """
    analytics = AnalyticsService(db)
    try:
        stats = analytics.get_daily_job_stats(target_date=target_date)
        return stats
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving daily stats: {str(e)}")


@router.get("/top-industries", response_model=TopIndustriesResponse)
async def get_top_industries(
    target_date: Optional[date] = None,
    limit: int = Query(10, ge=1, le=50),
    db: Session = Depends(get_db),
):
    """
    Get industries with most job openings

    - **target_date**: Date to analyze (defaults to today, format: YYYY-MM-DD)
    - **limit**: Number of top industries to return (1-50)
    """
    analytics = AnalyticsService(db)
    try:
        stats = analytics.get_top_industries(target_date=target_date, limit=limit)
        return stats
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving top industries: {str(e)}")


@router.get("/industry-trend/{industry}", response_model=JobTrendResponse)
async def get_industry_trend(
    industry: str,
    days: int = Query(30, ge=1, le=365),
    location: Optional[str] = None,
    db: Session = Depends(get_db),
):
    """
    Get job posting trends for a specific industry over time

    - **industry**: Industry name
    - **days**: Number of days to analyze (1-365)
    - **location**: Optional location filter
    """
    analytics = AnalyticsService(db)
    try:
        trend = analytics.get_industry_trend(
            industry=industry, days=days, location=location
        )
        return trend
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving trend data: {str(e)}")


@router.post("/update-stats")
async def update_industry_stats(db: Session = Depends(get_db)):
    """
    Update industry statistics for all collected jobs

    This endpoint triggers a recalculation of statistics for all industries
    """
    collector = JobCollector(db)
    try:
        await collector.collect_and_update_stats()
        return {
            "status": "success",
            "message": "Industry statistics updated successfully",
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error updating stats: {str(e)}")
