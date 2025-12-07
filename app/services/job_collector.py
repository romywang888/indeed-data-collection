import logging
from typing import Optional, List, Dict, Any
from datetime import datetime, date
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.services.indeed_client import IndeedClient
from app.models.job import Job
from app.models.industry import IndustryStats
from app.schemas.job import JobCreate

logger = logging.getLogger(__name__)


class JobCollector:
    """Service for collecting and storing job data"""

    def __init__(self, db: Session):
        self.db = db
        self.indeed_client = IndeedClient()

    async def collect_daily_jobs(
        self,
        location: Optional[str] = None,
        industry: Optional[str] = None,
    ) -> Dict[str, int]:
        """
        Collect jobs posted in the last 24 hours

        Args:
            location: Location filter
            industry: Industry filter

        Returns:
            Dictionary with collection statistics
        """
        logger.info("Starting daily job collection")
        jobs_data = await self.indeed_client.get_daily_jobs(
            location=location, industry=industry
        )

        new_jobs = 0
        updated_jobs = 0

        for job_data in jobs_data:
            parsed_job = self.indeed_client.parse_job_data(job_data)

            # Check if job already exists
            existing_job = (
                self.db.query(Job)
                .filter(Job.job_key == parsed_job["job_key"])
                .first()
            )

            if existing_job:
                # Update existing job
                for key, value in parsed_job.items():
                    setattr(existing_job, key, value)
                updated_jobs += 1
            else:
                # Create new job
                job = Job(**parsed_job)
                self.db.add(job)
                new_jobs += 1

        self.db.commit()

        logger.info(
            f"Daily collection complete: {new_jobs} new jobs, {updated_jobs} updated"
        )
        return {"new_jobs": new_jobs, "updated_jobs": updated_jobs, "total": len(jobs_data)}

    async def collect_industry_jobs(
        self,
        industry: str,
        location: Optional[str] = None,
        max_results: int = 500,
    ) -> Dict[str, int]:
        """
        Collect jobs for a specific industry

        Args:
            industry: Industry name
            location: Location filter
            max_results: Maximum jobs to collect

        Returns:
            Dictionary with collection statistics
        """
        logger.info(f"Collecting jobs for industry: {industry}")
        jobs_data = await self.indeed_client.get_jobs_by_industry(
            industry=industry, location=location, max_results=max_results
        )

        new_jobs = 0
        updated_jobs = 0

        for job_data in jobs_data:
            parsed_job = self.indeed_client.parse_job_data(job_data)
            parsed_job["industry"] = industry

            existing_job = (
                self.db.query(Job)
                .filter(Job.job_key == parsed_job["job_key"])
                .first()
            )

            if existing_job:
                for key, value in parsed_job.items():
                    setattr(existing_job, key, value)
                updated_jobs += 1
            else:
                job = Job(**parsed_job)
                self.db.add(job)
                new_jobs += 1

        self.db.commit()

        logger.info(
            f"Industry collection complete for {industry}: {new_jobs} new, {updated_jobs} updated"
        )
        return {"new_jobs": new_jobs, "updated_jobs": updated_jobs, "total": len(jobs_data)}

    async def collect_and_update_stats(self) -> None:
        """
        Collect jobs and update industry statistics
        """
        today = date.today()

        # Get unique industries from existing jobs
        industries = (
            self.db.query(Job.industry)
            .filter(Job.industry.isnot(None))
            .filter(Job.is_active == True)
            .distinct()
            .all()
        )

        for (industry,) in industries:
            self._update_industry_stats(industry, today)

        self.db.commit()
        logger.info("Industry statistics updated")

    def _update_industry_stats(self, industry: str, target_date: date) -> None:
        """Update statistics for a specific industry"""

        # Count jobs by various criteria
        total_jobs = (
            self.db.query(func.count(Job.id))
            .filter(Job.industry == industry)
            .filter(Job.is_active == True)
            .scalar()
        )

        new_jobs_today = (
            self.db.query(func.count(Job.id))
            .filter(Job.industry == industry)
            .filter(func.date(Job.collected_date) == target_date)
            .scalar()
        )

        # Salary statistics
        salary_stats = (
            self.db.query(
                func.avg(Job.salary_min).label("avg_salary"),
                func.percentile_cont(0.5).within_group(Job.salary_min).label("median_salary"),
                func.min(Job.salary_min).label("min_salary"),
                func.max(Job.salary_max).label("max_salary"),
            )
            .filter(Job.industry == industry)
            .filter(Job.is_active == True)
            .filter(Job.salary_min.isnot(None))
            .first()
        )

        # Job type counts
        fulltime = (
            self.db.query(func.count(Job.id))
            .filter(Job.industry == industry)
            .filter(Job.job_type.ilike("%full%time%"))
            .filter(Job.is_active == True)
            .scalar()
        )

        parttime = (
            self.db.query(func.count(Job.id))
            .filter(Job.industry == industry)
            .filter(Job.job_type.ilike("%part%time%"))
            .filter(Job.is_active == True)
            .scalar()
        )

        contract = (
            self.db.query(func.count(Job.id))
            .filter(Job.industry == industry)
            .filter(Job.job_type.ilike("%contract%"))
            .filter(Job.is_active == True)
            .scalar()
        )

        # Check if stats already exist for today
        existing_stats = (
            self.db.query(IndustryStats)
            .filter(IndustryStats.industry == industry)
            .filter(IndustryStats.date == target_date)
            .first()
        )

        stats_data = {
            "industry": industry,
            "date": target_date,
            "total_jobs": total_jobs or 0,
            "new_jobs_today": new_jobs_today or 0,
            "active_jobs": total_jobs or 0,
            "avg_salary": salary_stats.avg_salary if salary_stats else None,
            "median_salary": salary_stats.median_salary if salary_stats else None,
            "min_salary": salary_stats.min_salary if salary_stats else None,
            "max_salary": salary_stats.max_salary if salary_stats else None,
            "fulltime_count": fulltime or 0,
            "parttime_count": parttime or 0,
            "contract_count": contract or 0,
        }

        if existing_stats:
            for key, value in stats_data.items():
                setattr(existing_stats, key, value)
        else:
            stats = IndustryStats(**stats_data)
            self.db.add(stats)
