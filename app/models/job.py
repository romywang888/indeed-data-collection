from sqlalchemy import Column, String, Integer, Float, DateTime, Text, Boolean, JSON
from sqlalchemy.sql import func
from app.database.base import Base


class Job(Base):
    """Job model for storing job postings from Indeed"""

    __tablename__ = "jobs"

    id = Column(Integer, primary_key=True, index=True)
    job_key = Column(String(255), unique=True, index=True, nullable=False)

    # Basic job information
    title = Column(String(500), nullable=False, index=True)
    company = Column(String(255), nullable=False, index=True)
    location = Column(String(255), nullable=False)
    country = Column(String(100), index=True)
    city = Column(String(100), index=True)
    state = Column(String(100), index=True)

    # Job details
    description = Column(Text)
    job_type = Column(String(100), index=True)  # Full-time, Part-time, Contract, etc.
    salary_min = Column(Float, nullable=True)
    salary_max = Column(Float, nullable=True)
    salary_currency = Column(String(10), default="USD")

    # Classification
    category = Column(String(100), index=True)
    industry = Column(String(100), index=True)
    experience_level = Column(String(50))  # Entry, Mid, Senior, Executive

    # Source information
    source_url = Column(String(1000))
    indeed_url = Column(String(1000))
    sponsored = Column(Boolean, default=False)

    # Additional data
    requirements = Column(JSON, nullable=True)  # List of requirements
    benefits = Column(JSON, nullable=True)  # List of benefits
    skills = Column(JSON, nullable=True)  # List of required skills

    # Metadata
    posted_date = Column(DateTime(timezone=True), nullable=True)
    expires_date = Column(DateTime(timezone=True), nullable=True)
    collected_date = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_date = Column(DateTime(timezone=True), onupdate=func.now())

    # Status
    is_active = Column(Boolean, default=True, index=True)

    def __repr__(self):
        return f"<Job(id={self.id}, title='{self.title}', company='{self.company}')>"
