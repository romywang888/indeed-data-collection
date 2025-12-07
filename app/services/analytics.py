import logging
from typing import Optional, List, Dict, Any
from datetime import datetime, date, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import func, desc

from app.models.job import Job
from app.models.industry import IndustryStats

logger = logging.getLogger(__name__)


class AnalyticsService:
    """Service for analyzing job data"""

    def __init__(self, db: Session):
        self.db = db

    def get_daily_job_stats(self, target_date: Optional[date] = None) -> Dict[str, Any]:
        """
        Get statistics for jobs posted on a specific date

        Args:
            target_date: Date to analyze (defaults to today)

        Returns:
            Dictionary with daily statistics
        """
        if not target_date:
            target_date = date.today()

        # Count new jobs
        total_new_jobs = (
            self.db.query(func.count(Job.id))
            .filter(func.date(Job.collected_date) == target_date)
            .scalar()
        )

        # Jobs by industry
        jobs_by_industry = (
            self.db.query(Job.industry, func.count(Job.id).label("count"))
            .filter(func.date(Job.collected_date) == target_date)
            .filter(Job.industry.isnot(None))
            .group_by(Job.industry)
            .all()
        )

        # Jobs by type
        jobs_by_type = (
            self.db.query(Job.job_type, func.count(Job.id).label("count"))
            .filter(func.date(Job.collected_date) == target_date)
            .filter(Job.job_type.isnot(None))
            .group_by(Job.job_type)
            .all()
        )

        # Top companies
        top_companies = (
            self.db.query(Job.company, func.count(Job.id).label("count"))
            .filter(func.date(Job.collected_date) == target_date)
            .group_by(Job.company)
            .order_by(desc("count"))
            .limit(10)
            .all()
        )

        return {
            "date": target_date,
            "total_new_jobs": total_new_jobs or 0,
            "jobs_by_industry": {industry: count for industry, count in jobs_by_industry},
            "jobs_by_type": {job_type: count for job_type, count in jobs_by_type},
            "top_companies": [
                {"company": company, "count": count}
                for company, count in top_companies
            ],
        }

    def get_top_industries(
        self, target_date: Optional[date] = None, limit: int = 10
    ) -> Dict[str, Any]:
        """
        Get industries with most job openings

        Args:
            target_date: Date to analyze
            limit: Number of top industries to return

        Returns:
            Dictionary with top industries
        """
        if not target_date:
            target_date = date.today()

        top_industries = (
            self.db.query(
                IndustryStats.industry,
                IndustryStats.total_jobs,
                IndustryStats.new_jobs_today,
                IndustryStats.avg_salary,
            )
            .filter(IndustryStats.date == target_date)
            .order_by(desc(IndustryStats.total_jobs))
            .limit(limit)
            .all()
        )

        total_jobs = sum(stats.total_jobs for stats in top_industries)

        return {
            "date": target_date,
            "industries": [
                {
                    "industry": stats.industry,
                    "total_jobs": stats.total_jobs,
                    "new_jobs_today": stats.new_jobs_today,
                    "avg_salary": stats.avg_salary,
                }
                for stats in top_industries
            ],
            "total_jobs": total_jobs,
        }

    def get_industry_trend(
        self,
        industry: str,
        days: int = 30,
        location: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Get job posting trends for an industry over time

        Args:
            industry: Industry name
            days: Number of days to analyze
            location: Optional location filter

        Returns:
            Dictionary with trend data
        """
        end_date = date.today()
        start_date = end_date - timedelta(days=days)

        query = (
            self.db.query(
                IndustryStats.date,
                IndustryStats.total_jobs,
                IndustryStats.new_jobs_today,
                IndustryStats.avg_salary,
            )
            .filter(IndustryStats.industry == industry)
            .filter(IndustryStats.date >= start_date)
            .filter(IndustryStats.date <= end_date)
        )

        if location:
            query = query.filter(IndustryStats.location == location)

        trend_data = query.order_by(IndustryStats.date).all()

        daily_counts = [
            {
                "date": str(data.date),
                "total_jobs": data.total_jobs,
                "new_jobs": data.new_jobs_today,
                "avg_salary": data.avg_salary,
            }
            for data in trend_data
        ]

        total_jobs = sum(data.total_jobs for data in trend_data) if trend_data else 0
        avg_daily = total_jobs / len(trend_data) if trend_data else 0

        return {
            "start_date": start_date,
            "end_date": end_date,
            "industry": industry,
            "location": location,
            "daily_counts": daily_counts,
            "total_jobs": total_jobs,
            "avg_daily_jobs": round(avg_daily, 2),
        }

    def search_jobs(
        self,
        query: Optional[str] = None,
        location: Optional[str] = None,
        industry: Optional[str] = None,
        job_type: Optional[str] = None,
        salary_min: Optional[float] = None,
        experience_level: Optional[str] = None,
        days_ago: Optional[int] = None,
        limit: int = 100,
        offset: int = 0,
    ) -> List[Job]:
        """
        Search jobs in database with filters

        Args:
            query: Search query for title/description
            location: Location filter
            industry: Industry filter
            job_type: Job type filter
            salary_min: Minimum salary filter
            experience_level: Experience level filter
            days_ago: Only jobs from last N days
            limit: Maximum results to return
            offset: Number of results to skip

        Returns:
            List of Job objects
        """
        db_query = self.db.query(Job).filter(Job.is_active == True)

        if query:
            search_filter = f"%{query}%"
            db_query = db_query.filter(
                (Job.title.ilike(search_filter)) | (Job.description.ilike(search_filter))
            )

        if location:
            location_filter = f"%{location}%"
            db_query = db_query.filter(Job.location.ilike(location_filter))

        if industry:
            db_query = db_query.filter(Job.industry.ilike(f"%{industry}%"))

        if job_type:
            db_query = db_query.filter(Job.job_type.ilike(f"%{job_type}%"))

        if salary_min:
            db_query = db_query.filter(Job.salary_min >= salary_min)

        if experience_level:
            db_query = db_query.filter(
                Job.experience_level.ilike(f"%{experience_level}%")
            )

        if days_ago:
            cutoff_date = datetime.now() - timedelta(days=days_ago)
            db_query = db_query.filter(Job.collected_date >= cutoff_date)

        results = (
            db_query.order_by(desc(Job.collected_date))
            .offset(offset)
            .limit(limit)
            .all()
        )

        return results
