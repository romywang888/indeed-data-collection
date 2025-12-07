import logging
from celery import shared_task
from typing import Optional

from app.database import SessionLocal
from app.services.job_collector import JobCollector
from app.config import settings

logger = logging.getLogger(__name__)


@shared_task(name="app.worker.tasks.collect_daily_jobs_task")
def collect_daily_jobs_task(
    location: Optional[str] = None,
    industry: Optional[str] = None,
):
    """
    Celery task to collect daily jobs

    Args:
        location: Optional location filter
        industry: Optional industry filter

    Returns:
        Dictionary with collection results
    """
    logger.info("Starting daily job collection task")
    db = SessionLocal()

    try:
        collector = JobCollector(db)
        import asyncio

        result = asyncio.run(
            collector.collect_daily_jobs(location=location, industry=industry)
        )
        logger.info(f"Daily job collection completed: {result}")
        return result
    except Exception as e:
        logger.error(f"Error in daily job collection task: {e}")
        raise
    finally:
        db.close()


@shared_task(name="app.worker.tasks.collect_industry_jobs_task")
def collect_industry_jobs_task(
    industry: str,
    location: Optional[str] = None,
    max_results: int = 500,
):
    """
    Celery task to collect jobs for a specific industry

    Args:
        industry: Industry name
        location: Optional location filter
        max_results: Maximum number of results

    Returns:
        Dictionary with collection results
    """
    logger.info(f"Starting industry job collection task for: {industry}")
    db = SessionLocal()

    try:
        collector = JobCollector(db)
        import asyncio

        result = asyncio.run(
            collector.collect_industry_jobs(
                industry=industry, location=location, max_results=max_results
            )
        )
        logger.info(f"Industry job collection completed: {result}")
        return result
    except Exception as e:
        logger.error(f"Error in industry job collection task: {e}")
        raise
    finally:
        db.close()


@shared_task(name="app.worker.tasks.update_industry_stats_task")
def update_industry_stats_task():
    """
    Celery task to update industry statistics

    Returns:
        Dictionary with update results
    """
    logger.info("Starting industry stats update task")
    db = SessionLocal()

    try:
        collector = JobCollector(db)
        import asyncio

        asyncio.run(collector.collect_and_update_stats())
        logger.info("Industry stats update completed")
        return {"status": "success", "message": "Industry statistics updated"}
    except Exception as e:
        logger.error(f"Error in industry stats update task: {e}")
        raise
    finally:
        db.close()


@shared_task(name="app.worker.tasks.collect_multiple_industries_task")
def collect_multiple_industries_task(industries: list, location: Optional[str] = None):
    """
    Celery task to collect jobs for multiple industries

    Args:
        industries: List of industry names
        location: Optional location filter

    Returns:
        Dictionary with collection results for all industries
    """
    logger.info(f"Starting collection for {len(industries)} industries")
    results = {}

    for industry in industries:
        try:
            result = collect_industry_jobs_task(industry=industry, location=location)
            results[industry] = result
        except Exception as e:
            logger.error(f"Error collecting jobs for {industry}: {e}")
            results[industry] = {"error": str(e)}

    logger.info(f"Multi-industry collection completed: {len(results)} industries processed")
    return results
