from typing import List, Dict, Any, Optional
from datetime import datetime

def apply_filters(jobs: List[Dict[str, Any]], filters: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Apply filters to job listings"""
    filtered_jobs = jobs.copy()
    
    # Apply date range filter
    if filters.get('start_date'):
        filtered_jobs = [
            job for job in filtered_jobs
            if datetime.fromisoformat(job['created_at']) >= datetime.combine(
                filters['start_date'], datetime.min.time()
            )
        ]
    
    if filters.get('end_date'):
        filtered_jobs = [
            job for job in filtered_jobs
            if datetime.fromisoformat(job['created_at']) <= datetime.combine(
                filters['end_date'], datetime.max.time()
            )
        ]
    
    # Apply location filter
    if filters.get('location'):
        filtered_jobs = [
            job for job in filtered_jobs
            if job['location'].lower() == filters['location'].lower()
        ]
    
    # Apply company filter
    if filters.get('company'):
        filtered_jobs = [
            job for job in filtered_jobs
            if job['company'].lower() == filters['company'].lower()
        ]
    
    # Apply salary range filter
    if filters.get('min_salary'):
        filtered_jobs = [
            job for job in filtered_jobs
            if _parse_salary(job.get('salary', '0')) >= filters['min_salary']
        ]
    
    if filters.get('max_salary'):
        filtered_jobs = [
            job for job in filtered_jobs
            if _parse_salary(job.get('salary', '0')) <= filters['max_salary']
        ]
    
    # Apply status filter
    if filters.get('status'):
        filtered_jobs = [
            job for job in filtered_jobs
            if job['status'].lower() == filters['status'].lower()
        ]
    
    return filtered_jobs

def _parse_salary(salary_str: str) -> float:
    """Parse salary string to numeric value"""
    if not salary_str:
        return 0.0
    
    # Remove currency symbols and 'k' suffix
    salary_str = salary_str.replace('$', '').replace(',', '').lower()
    
    # Handle salary ranges (take the lower bound)
    if '-' in salary_str:
        salary_str = salary_str.split('-')[0]
    
    # Handle 'k' suffix
    if 'k' in salary_str:
        salary_str = salary_str.replace('k', '')
        multiplier = 1000
    else:
        multiplier = 1
    
    try:
        return float(salary_str) * multiplier
    except ValueError:
        return 0.0