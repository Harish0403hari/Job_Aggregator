import pytest
from parser.job_parser import JobParser
from parser.templates import JobTemplate

@pytest.fixture
def job_parser():
    return JobParser()

@pytest.fixture
def sample_job_text():
    return """
    Software Engineer Position Available
    
    We're hiring a Software Engineer at TechCorp in New York City!
    
    Required Skills:
    - Python, Java, JavaScript
    - AWS, Docker, Kubernetes
    - CI/CD pipelines
    
    Benefits:
    - Health insurance
    - 401(k) matching
    - Flexible work hours
    
    Salary: $100k-150k per year
    
    Contact: careers@techcorp.com or call 123-456-7890
    """

def test_parse_job_posting(job_parser, sample_job_text):
    """Test parsing a job posting"""
    job_data = job_parser.parse(sample_job_text)
    
    assert job_data['title'].lower() == 'software engineer'
    assert job_data['company'] == 'TechCorp'
    assert job_data['location'] == 'New York City'
    assert job_data['salary'] == '$100k-150k per year'
    assert len(job_data['requirements']) >= 3
    assert len(job_data['benefits']) >= 3
    assert job_data['contact']['email'] == 'careers@techcorp.com'
    assert job_data['contact']['phone'] == '123-456-7890'

def test_job_template():
    """Test job template model"""
    job_data = {
        'title': 'Software Engineer',
        'company': 'TechCorp',
        'location': 'New York City',
        'description': 'Sample description',
        'salary': '$100k',
        'requirements': ['Python', 'Java'],
        'benefits': ['Health insurance'],
        'contact': {'email': 'test@example.com'}
    }
    
    job = JobTemplate(**job_data)
    assert job.title == job_data['title']
    assert job.company == job_data['company']
    assert job.requirements == job_data['requirements']
    assert job.status == 'active'  # default value

def test_invalid_job_data(job_parser):
    """Test parsing invalid job data"""
    with pytest.raises(ValueError):
        job_parser.parse("Too short")