import spacy
from typing import Dict, Any, Optional
import re
from .templates import JobTemplate
from config import SPACY_MODEL, REQUIRED_JOB_FIELDS

class JobParser:
    def __init__(self):
        self.nlp = spacy.load(SPACY_MODEL)
        self.job_template = JobTemplate()

    async def parse(self, text: str) -> Dict[str, Any]:
        """Parse job posting text and extract structured information"""
        doc = self.nlp(text)
        
        # Initialize job data
        job_data = {
            "title": self._extract_job_title(doc),
            "company": self._extract_company(doc),
            "location": self._extract_location(doc),
            "description": text,  # Store original text as description
            "salary": self._extract_salary(doc),
            "requirements": self._extract_requirements(doc),
            "benefits": self._extract_benefits(doc),
            "contact": self._extract_contact_info(doc)
        }
        
        # Validate required fields
        self._validate_job_data(job_data)
        
        return job_data

    def _extract_job_title(self, doc) -> str:
        """Extract job title from text"""
        # Look for common job title patterns
        title_pattern = r'(?i)(looking for|hiring|need|wanted|position|role|job).*?(engineer|developer|manager|consultant|analyst|designer)'
        matches = re.search(title_pattern, doc.text)
        if matches:
            return matches.group(2).strip().title()
        return ""

    def _extract_company(self, doc) -> str:
        """Extract company name from text"""
        # Look for company entities
        for ent in doc.ents:
            if ent.label_ in ['ORG']:
                return ent.text
        return ""

    def _extract_location(self, doc) -> str:
        """Extract location information"""
        # Look for location entities
        for ent in doc.ents:
            if ent.label_ in ['GPE', 'LOC']:
                return ent.text
        return ""

    def _extract_salary(self, doc) -> Optional[str]:
        """Extract salary information"""
        salary_pattern = r'\$\d{1,3}(?:,\d{3})*(?:\s*-\s*\$\d{1,3}(?:,\d{3})*)?(?:\s*k)?(?:\s*per\s*year|\s*annual|\s*/\s*yr)?'
        matches = re.search(salary_pattern, doc.text)
        if matches:
            return matches.group(0)
        return None

    def _extract_requirements(self, doc) -> list:
        """Extract job requirements"""
        requirements = []
        requirement_patterns = [
            r'required skills?:?\s*(.*?)(?=\n|$)',
            r'requirements?:?\s*(.*?)(?=\n|$)',
            r'qualifications?:?\s*(.*?)(?=\n|$)'
        ]
        
        for pattern in requirement_patterns:
            matches = re.search(pattern, doc.text, re.I)
            if matches:
                requirements.extend([req.strip() for req in matches.group(1).split(',')])
        
        return requirements

    def _extract_benefits(self, doc) -> list:
        """Extract job benefits"""
        benefits = []
        benefit_patterns = [
            r'benefits?:?\s*(.*?)(?=\n|$)',
            r'perks?:?\s*(.*?)(?=\n|$)',
            r'we offer:?\s*(.*?)(?=\n|$)'
        ]
        
        for pattern in benefit_patterns:
            matches = re.search(pattern, doc.text, re.I)
            if matches:
                benefits.extend([benefit.strip() for benefit in matches.group(1).split(',')])
        
        return benefits

    def _extract_contact_info(self, doc) -> Dict[str, str]:
        """Extract contact information"""
        contact_info = {}
        
        # Extract email
        email_pattern = r'[\w\.-]+@[\w\.-]+'
        email_match = re.search(email_pattern, doc.text)
        if email_match:
            contact_info['email'] = email_match.group(0)
        
        # Extract phone
        phone_pattern = r'\d{10}|\d{3}[-.]?\d{3}[-.]?\d{4}'
        phone_match = re.search(phone_pattern, doc.text)
        if phone_match:
            contact_info['phone'] = phone_match.group(0)
        
        return contact_info

    def _validate_job_data(self, job_data: Dict[str, Any]) -> None:
        """Validate that all required fields are present"""
        missing_fields = [field for field in REQUIRED_JOB_FIELDS if not job_data.get(field)]
        if missing_fields:
            raise ValueError(f"Missing required fields: {', '.join(missing_fields)}")