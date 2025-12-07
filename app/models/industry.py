from sqlalchemy import Column, String, Integer, Float, DateTime, Date
from sqlalchemy.sql import func
from app.database.base import Base


class JobCategory(Base):
    """Model for job categories/industries"""

    __tablename__ = "job_categories"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False, index=True)
    description = Column(String(500))
    parent_category = Column(String(100), nullable=True)

    created_date = Column(DateTime(timezone=True), server_default=func.now())
    updated_date = Column(DateTime(timezone=True), onupdate=func.now())

    def __repr__(self):
        return f"<JobCategory(name='{self.name}')>"


class IndustryStats(Base):
    """Model for storing industry statistics"""

    __tablename__ = "industry_stats"

    id = Column(Integer, primary_key=True, index=True)

    # Dimensions
    industry = Column(String(100), nullable=False, index=True)
    location = Column(String(255), nullable=True, index=True)
    date = Column(Date, nullable=False, index=True)

    # Metrics
    total_jobs = Column(Integer, default=0)
    new_jobs_today = Column(Integer, default=0)
    active_jobs = Column(Integer, default=0)
    expired_jobs = Column(Integer, default=0)

    # Salary statistics
    avg_salary = Column(Float, nullable=True)
    median_salary = Column(Float, nullable=True)
    min_salary = Column(Float, nullable=True)
    max_salary = Column(Float, nullable=True)

    # Job type distribution
    fulltime_count = Column(Integer, default=0)
    parttime_count = Column(Integer, default=0)
    contract_count = Column(Integer, default=0)
    temporary_count = Column(Integer, default=0)

    # Metadata
    created_date = Column(DateTime(timezone=True), server_default=func.now())
    updated_date = Column(DateTime(timezone=True), onupdate=func.now())

    def __repr__(self):
        return f"<IndustryStats(industry='{self.industry}', date='{self.date}', total_jobs={self.total_jobs})>"
