# Indeed Data Collection Microservice

A Python microservice application for collecting and analyzing job data from the Indeed API. This service provides REST API endpoints for collecting daily job postings, analyzing industry trends, and searching for specific types of jobs.

## Features

- **Daily Job Collection**: Automatically collect jobs posted in the last 24 hours
- **Industry-Specific Collection**: Collect jobs for specific industries or categories
- **Advanced Search**: Search jobs with multiple filters (location, salary, experience level, etc.)
- **Analytics & Insights**:
  - Daily job statistics
  - Top industries by job count
  - Industry trends over time
  - Salary statistics by industry
- **Background Tasks**: Automated data collection using Celery
- **RESTful API**: FastAPI-based endpoints with automatic documentation
- **Database Storage**: PostgreSQL for persistent data storage
- **Containerized**: Docker and Docker Compose support

## Architecture

```
indeed-data-collection/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI application entry point
│   ├── config/
│   │   ├── __init__.py
│   │   └── settings.py        # Configuration management
│   ├── models/
│   │   ├── __init__.py
│   │   ├── job.py             # Job data models
│   │   └── industry.py        # Industry statistics models
│   ├── services/
│   │   ├── __init__.py
│   │   ├── indeed_client.py   # Indeed API client
│   │   ├── job_collector.py   # Job collection service
│   │   └── analytics.py       # Analytics service
│   ├── api/
│   │   ├── __init__.py
│   │   ├── routes/
│   │   │   ├── __init__.py
│   │   │   ├── jobs.py        # Job endpoints
│   │   │   └── analytics.py   # Analytics endpoints
│   │   └── dependencies.py
│   ├── database/
│   │   ├── __init__.py
│   │   ├── session.py         # Database session
│   │   └── base.py            # Database base
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── job.py             # Pydantic schemas for jobs
│   │   └── analytics.py       # Pydantic schemas for analytics
│   └── worker/
│       ├── __init__.py
│       ├── celery_app.py      # Celery configuration
│       └── tasks.py           # Celery tasks
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
├── .env.example
└── README.md
```

## Prerequisites

- Python 3.11+
- PostgreSQL 15+
- Redis 7+
- Docker and Docker Compose (for containerized deployment)
- Indeed API credentials (API key and Publisher ID)

## Installation

### Local Development

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd indeed-data-collection
   ```

2. **Create virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**:
   ```bash
   cp .env.example .env
   # Edit .env and add your Indeed API credentials
   ```

5. **Set up database**:
   ```bash
   # Make sure PostgreSQL is running
   # Database tables will be created automatically on first run
   ```

6. **Run the application**:
   ```bash
   uvicorn app.main:app --reload
   ```

### Docker Deployment

1. **Configure environment**:
   ```bash
   cp .env.example .env
   # Edit .env and add your Indeed API credentials
   ```

2. **Start services**:
   ```bash
   docker-compose up -d
   ```

3. **Check status**:
   ```bash
   docker-compose ps
   ```

4. **View logs**:
   ```bash
   docker-compose logs -f api
   ```

## Configuration

Edit the `.env` file to configure the application:

```env
# Indeed API Configuration
INDEED_API_KEY=your_indeed_api_key_here
INDEED_PUBLISHER_ID=your_publisher_id_here

# Database Configuration
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/indeed_jobs

# Redis Configuration
REDIS_URL=redis://localhost:6379/0

# Application Settings
DEBUG=True
LOG_LEVEL=INFO
COLLECTION_INTERVAL_HOURS=24
MAX_RESULTS_PER_REQUEST=100
DEFAULT_LOCATION=United States
```

## API Documentation

Once the application is running, access the interactive API documentation:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### Main Endpoints

#### Job Collection

- `POST /jobs/collect/daily` - Collect jobs from last 24 hours
- `POST /jobs/collect/industry/{industry}` - Collect jobs for specific industry
- `GET /jobs/search` - Search jobs with filters
- `GET /jobs/{job_id}` - Get specific job details

#### Analytics

- `GET /analytics/daily` - Get daily job statistics
- `GET /analytics/top-industries` - Get industries with most openings
- `GET /analytics/industry-trend/{industry}` - Get trend data for industry
- `POST /analytics/update-stats` - Update industry statistics

## Usage Examples

### Collect Daily Jobs

```bash
curl -X POST "http://localhost:8000/jobs/collect/daily?location=New%20York"
```

### Collect Jobs for Specific Industry

```bash
curl -X POST "http://localhost:8000/jobs/collect/industry/Software%20Engineering?location=California&max_results=500"
```

### Search Jobs

```bash
curl -X GET "http://localhost:8000/jobs/search?query=python%20developer&location=Remote&salary_min=80000&limit=50"
```

### Get Daily Statistics

```bash
curl -X GET "http://localhost:8000/analytics/daily"
```

### Get Top Industries

```bash
curl -X GET "http://localhost:8000/analytics/top-industries?limit=10"
```

### Get Industry Trend

```bash
curl -X GET "http://localhost:8000/analytics/industry-trend/Technology?days=30"
```

## Background Tasks

The application uses Celery for background task processing:

### Scheduled Tasks

- **Daily Job Collection**: Runs every day at midnight UTC
- **Industry Stats Update**: Runs every day at 1 AM UTC

### Manual Task Execution

```python
# Using Celery directly
from app.worker.tasks import collect_daily_jobs_task

# Queue the task
result = collect_daily_jobs_task.delay(location="San Francisco")

# Check task status
print(result.state)
```

## Data Models

### Job Model

Stores individual job postings with:
- Basic information (title, company, location)
- Job details (description, type, salary)
- Classification (category, industry, experience level)
- Metadata (posted date, collection date)

### Industry Statistics Model

Aggregated statistics including:
- Job counts (total, new, active)
- Salary statistics (avg, median, min, max)
- Job type distribution
- Daily trends

## Development

### Running Tests

```bash
pytest
```

### Code Formatting

```bash
black app/
```

### Type Checking

```bash
mypy app/
```

## Indeed API Setup

To use this application, you need Indeed API credentials:

1. Visit [Indeed Publisher Portal](https://www.indeed.com/publisher)
2. Sign up for a publisher account
3. Get your Publisher ID and API Key
4. Add credentials to `.env` file

**Note**: Indeed API has rate limits and terms of service. Make sure to review and comply with their usage policies.

## Troubleshooting

### Database Connection Issues

```bash
# Check if PostgreSQL is running
docker-compose ps postgres

# View database logs
docker-compose logs postgres
```

### Celery Worker Issues

```bash
# Check worker status
docker-compose ps celery-worker

# View worker logs
docker-compose logs celery-worker
```

### API Connection Issues

```bash
# Check API logs
docker-compose logs api

# Verify environment variables
docker-compose exec api env | grep INDEED
```

## Performance Optimization

- **Connection Pooling**: Database connection pool configured for optimal performance
- **Async Operations**: Async/await for non-blocking API calls
- **Batch Processing**: Celery for background batch processing
- **Caching**: Redis available for implementing caching strategies
- **Pagination**: All list endpoints support pagination

## Security Considerations

- API keys stored in environment variables
- Database credentials not committed to version control
- Input validation using Pydantic schemas
- SQL injection prevention via SQLAlchemy ORM
- CORS configuration for production environments

## Monitoring

### Health Checks

```bash
curl http://localhost:8000/health
```

### Application Metrics

Monitor through logs:
```bash
docker-compose logs -f api | grep -i "error\|warning"
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## License

[Specify your license here]

## Support

For issues and questions:
- Create an issue in the repository
- Contact: [your-email@example.com]

## Roadmap

- [ ] Add support for more job boards (LinkedIn, Glassdoor)
- [ ] Implement data export features (CSV, Excel)
- [ ] Add email notifications for new jobs
- [ ] Create data visualization dashboard
- [ ] Add machine learning for job recommendations
- [ ] Implement full-text search with Elasticsearch
- [ ] Add GraphQL API support

## Acknowledgments

- FastAPI for the excellent web framework
- Indeed for providing job data API
- SQLAlchemy for database ORM
- Celery for distributed task processing
