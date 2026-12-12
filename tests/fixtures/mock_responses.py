"""Mock API and LLM responses for testing."""

# Mock Adzuna API response with diverse postings
MOCK_ADZUNA_RESPONSE = {
    "results": [
        {
            "id": "12345",
            "title": "Senior Python Developer",
            "company": {"display_name": "Tech Corp"},
            "location": {"display_name": "San Francisco, CA"},
            "created": "2024-01-15T10:00:00Z",
            "description": "We are looking for a senior Python developer with Django experience. Must know Docker, Kubernetes, and PostgreSQL. AWS experience preferred.",
            "salary_min": 120000.0,
            "salary_max": 160000.0,
            "category": {"label": "IT Jobs"},
            "contract_time": "full_time",
            "redirect_url": "https://example.com/job/12345",
        },
        {
            "id": "12346",
            "title": "Python Engineer",
            "company": {"display_name": "StartupCo"},
            "location": {"display_name": "New York, NY"},
            "created": "2024-01-14T09:30:00Z",
            "description": "Join our team as a Python engineer. Experience with FastAPI, Redis, and MongoDB required. Knowledge of CI/CD pipelines essential.",
            "salary_min": 100000.0,
            "salary_max": 140000.0,
            "category": {"label": "IT Jobs"},
            "contract_time": "full_time",
            "redirect_url": "https://example.com/job/12346",
        },
        {
            "id": "12347",
            "title": "Backend Developer - Python",
            "company": {"display_name": "MegaCorp Inc"},
            "location": {"display_name": "Austin, TX"},
            "created": "2024-01-13T14:00:00Z",
            "description": "Backend developer role focused on Python microservices. Skills needed: Python, Flask, RabbitMQ, Docker. Agile team environment.",
            "salary_min": 90000.0,
            "salary_max": 120000.0,
            "category": {"label": "IT Jobs"},
            "contract_time": "full_time",
            "redirect_url": "https://example.com/job/12347",
        },
        {
            "id": "12348",
            "title": "Full Stack Python Developer",
            "company": {"display_name": "WebSolutions"},
            "location": {"display_name": "Seattle, WA"},
            "created": "2024-01-12T11:00:00Z",
            "description": "Full stack position with Python backend focus. React, Django REST Framework, PostgreSQL, Git required. Remote friendly.",
            "category": {"label": "IT Jobs"},
            "contract_time": "full_time",
            "redirect_url": "https://example.com/job/12348",
            # No salary data
        },
        {
            "id": "12349",
            "title": "Python Data Engineer",
            "company": {"display_name": "DataTech"},
            "location": {"display_name": "Boston, MA"},
            "created": "2024-01-11T08:00:00Z",
            "description": "Data engineering role requiring Python, Spark, Airflow, and Snowflake. Strong SQL skills mandatory. Experience with ETL pipelines.",
            "salary_min": 110000.0,
            "salary_max": 150000.0,
            "category": {"label": "IT Jobs"},
            "contract_time": "full_time",
            "redirect_url": "https://example.com/job/12349",
            "salary_is_predicted": "1",  # This is a predicted salary
        },
        {
            "id": "12350",
            "title": "Junior Python Developer",
            "company": {"display_name": "StartupCo"},
            "location": {"display_name": "New York, NY"},
            "created": "2024-01-10T13:00:00Z",
            "description": "Entry-level Python developer position. Learn Django, REST APIs, and modern development practices. Great mentorship.",
            "salary_min": 60000.0,
            "salary_max": 80000.0,
            "category": {"label": "IT Jobs"},
            "contract_time": "full_time",
            "redirect_url": "https://example.com/job/12350",
        },
        {
            "id": "12351",
            "title": "Python DevOps Engineer",
            "company": {"display_name": "CloudFirst"},
            "location": {"display_name": "Denver, CO"},
            "created": "2024-01-09T16:00:00Z",
            "description": "DevOps engineer with Python automation skills. Terraform, Kubernetes, Jenkins, and AWS required. Infrastructure as code expertise.",
            "salary_min": 115000.0,
            "salary_max": 155000.0,
            "category": {"label": "IT Jobs"},
            "contract_time": "full_time",
            "redirect_url": "https://example.com/job/12351",
        },
        {
            "id": "12352",
            "title": "Machine Learning Engineer",
            "company": {"display_name": "AI Innovations"},
            "location": {"display_name": "San Francisco, CA"},
            "created": "2024-01-08T12:00:00Z",
            "description": "ML engineer position requiring Python, TensorFlow, PyTorch, and Scikit-Learn. Deep learning experience preferred. MLOps knowledge a plus.",
            "salary_min": 140000.0,
            "salary_max": 180000.0,
            "category": {"label": "IT Jobs"},
            "contract_time": "full_time",
            "redirect_url": "https://example.com/job/12352",
        },
        {
            "id": "12353",
            "title": "Python Software Engineer",
            "company": {"display_name": "Tech Corp"},
            "location": {"display_name": "San Francisco, CA"},
            "created": "2024-01-07T10:30:00Z",
            "description": "Software engineer for backend systems. Python, microservices, Kafka, Redis. Strong OOP and design patterns knowledge required.",
            "salary_min": 125000.0,
            "salary_max": 165000.0,
            "category": {"label": "IT Jobs"},
            "contract_time": "full_time",
            "redirect_url": "https://example.com/job/12353",
        },
        {
            "id": "12354",
            "title": "API Developer - Python",
            "company": {"display_name": "FinTech Solutions"},
            "location": {"display_name": "Chicago, IL"},
            "created": "2024-01-06T09:00:00Z",
            "description": "API development specialist with Python. FastAPI, GraphQL, OAuth, and API security expertise required. Financial services background helpful.",
            "category": {"label": "IT Jobs"},
            "contract_time": "full_time",
            "redirect_url": "https://example.com/job/12354",
            # No salary data
        },
    ],
    "count": 10,
    "mean": 115000.0,
    "__CLASS__": "Adzuna::API::Response::JobSearchResults",
}


# Mock LLM responses for skill extraction
MOCK_SKILL_EXTRACTION_RESPONSES = {
    "12345": """Python
Django
Docker
Kubernetes
PostgreSQL
AWS""",
    "12346": """Python
FastAPI
Redis
MongoDB
CI/CD""",
    "12347": """Python
Flask
RabbitMQ
Docker
Agile""",
    "12348": """Python
React
Django REST Framework
PostgreSQL
Git""",
    "12349": """Python
Spark
Airflow
Snowflake
SQL
ETL""",
    "12350": """Python
Django
REST API""",
    "12351": """Python
Terraform
Kubernetes
Jenkins
AWS""",
    "12352": """Python
TensorFlow
PyTorch
Scikit-Learn
MLOps""",
    "12353": """Python
Microservices
Kafka
Redis
OOP""",
    "12354": """Python
FastAPI
GraphQL
OAuth
API Security""",
}


# Mock clarity assessment responses
MOCK_CLARITY_CLEAR = {
    "is_clear": True,
    "missing_information": [],
    "questions": [],
}

MOCK_CLARITY_AMBIGUOUS = {
    "is_clear": False,
    "missing_information": ["job_title", "location"],
    "questions": [
        "What specific job role are you hiring for?",
        "In which location or region will this person work?",
    ],
}


# Mock search plan
MOCK_SEARCH_PLAN = {
    "canonical_title": "Python Developer",
    "title_variants": [
        "Python Engineer",
        "Backend Python Developer",
        "Python Software Engineer",
    ],
    "location": "United States",
    "country_code": "us",
    "date_range_days": 30,
    "target_count": 100,
    "seniority": "mid-level",
    "employment_type": "full_time",
    "currency": "USD",
    "assumptions": [],
}
