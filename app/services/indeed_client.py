import httpx
import logging
from typing import Optional, Dict, List, Any
from datetime import datetime, timedelta
from app.config import settings

logger = logging.getLogger(__name__)


class IndeedClient:
    """Client for interacting with Indeed API"""

    def __init__(self):
        self.api_url = settings.INDEED_API_URL
        self.api_key = settings.INDEED_API_KEY
        self.publisher_id = settings.INDEED_PUBLISHER_ID
        self.timeout = 30.0

    async def search_jobs(
        self,
        query: Optional[str] = None,
        location: Optional[str] = None,
        job_type: Optional[str] = None,
        days_back: Optional[int] = None,
        limit: int = 100,
        start: int = 0,
    ) -> Dict[str, Any]:
        """
        Search for jobs on Indeed

        Args:
            query: Search query (job title, keywords)
            location: Location (city, state, country)
            job_type: Job type filter
            days_back: Only show jobs from last N days
            limit: Number of results (max 100 per request)
            start: Starting position for pagination

        Returns:
            Dictionary containing search results
        """
        params = {
            "publisher": self.publisher_id,
            "v": "2",
            "format": "json",
            "limit": min(limit, settings.MAX_RESULTS_PER_REQUEST),
            "start": start,
        }

        if query:
            params["q"] = query

        if location:
            params["l"] = location
        else:
            params["l"] = settings.DEFAULT_LOCATION

        if job_type:
            params["jt"] = job_type

        if days_back:
            params["fromage"] = days_back

        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                logger.info(f"Searching Indeed jobs with params: {params}")
                response = await client.get(self.api_url, params=params)
                response.raise_for_status()
                data = response.json()
                logger.info(f"Retrieved {len(data.get('results', []))} jobs")
                return data
        except httpx.HTTPError as e:
            logger.error(f"HTTP error occurred while searching jobs: {e}")
            raise
        except Exception as e:
            logger.error(f"Error searching jobs: {e}")
            raise

    async def get_daily_jobs(
        self,
        location: Optional[str] = None,
        industry: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Get jobs posted in the last 24 hours

        Args:
            location: Location filter
            industry: Industry/category filter

        Returns:
            List of job dictionaries
        """
        all_jobs = []
        start = 0
        limit = settings.MAX_RESULTS_PER_REQUEST

        query = industry if industry else None

        while True:
            results = await self.search_jobs(
                query=query,
                location=location,
                days_back=1,
                limit=limit,
                start=start,
            )

            jobs = results.get("results", [])
            if not jobs:
                break

            all_jobs.extend(jobs)

            total_results = results.get("totalResults", 0)
            if start + limit >= total_results or start + limit >= 1000:
                break

            start += limit

        logger.info(f"Retrieved {len(all_jobs)} jobs from last 24 hours")
        return all_jobs

    async def get_jobs_by_industry(
        self,
        industry: str,
        location: Optional[str] = None,
        max_results: int = 500,
    ) -> List[Dict[str, Any]]:
        """
        Get jobs for a specific industry

        Args:
            industry: Industry/category name
            location: Location filter
            max_results: Maximum number of results to retrieve

        Returns:
            List of job dictionaries
        """
        all_jobs = []
        start = 0
        limit = settings.MAX_RESULTS_PER_REQUEST

        while len(all_jobs) < max_results:
            results = await self.search_jobs(
                query=industry,
                location=location,
                limit=limit,
                start=start,
            )

            jobs = results.get("results", [])
            if not jobs:
                break

            all_jobs.extend(jobs)

            total_results = results.get("totalResults", 0)
            if start + limit >= total_results or start + limit >= 1000:
                break

            start += limit

        logger.info(f"Retrieved {len(all_jobs)} jobs for industry: {industry}")
        return all_jobs[:max_results]

    def parse_job_data(self, job_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Parse raw job data from Indeed API into standardized format

        Args:
            job_data: Raw job data from Indeed API

        Returns:
            Standardized job dictionary
        """
        parsed = {
            "job_key": job_data.get("jobkey", ""),
            "title": job_data.get("jobtitle", ""),
            "company": job_data.get("company", ""),
            "location": job_data.get("formattedLocation", ""),
            "city": job_data.get("city", ""),
            "state": job_data.get("state", ""),
            "country": job_data.get("country", ""),
            "description": job_data.get("snippet", ""),
            "source_url": job_data.get("url", ""),
            "indeed_url": job_data.get("url", ""),
            "sponsored": job_data.get("sponsored", False),
            "posted_date": self._parse_date(job_data.get("date")),
        }

        # Extract salary if available
        if "salary" in job_data and job_data["salary"]:
            salary_info = self._parse_salary(job_data["salary"])
            parsed.update(salary_info)

        return parsed

    def _parse_date(self, date_str: Optional[str]) -> Optional[datetime]:
        """Parse date string from Indeed API"""
        if not date_str:
            return None

        try:
            return datetime.fromisoformat(date_str.replace("Z", "+00:00"))
        except:
            return None

    def _parse_salary(self, salary_str: str) -> Dict[str, Any]:
        """Parse salary information from string"""
        result = {
            "salary_min": None,
            "salary_max": None,
            "salary_currency": "USD",
        }

        # This is a simplified parser - you may want to enhance it
        # Example formats: "$50,000 - $70,000", "$60,000 a year"
        try:
            import re

            # Remove currency symbols and extract numbers
            numbers = re.findall(r"[\d,]+", salary_str.replace(",", ""))
            if numbers:
                if len(numbers) >= 2:
                    result["salary_min"] = float(numbers[0])
                    result["salary_max"] = float(numbers[1])
                else:
                    result["salary_min"] = float(numbers[0])
        except:
            pass

        return result
