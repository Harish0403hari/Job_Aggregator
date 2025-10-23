from sqlalchemy import Column, Integer, String, DateTime, Text, JSON
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime
from typing import Dict, Any

Base = declarative_base()

class JobPost(Base):
    """SQLAlchemy model for job posts"""
    __tablename__ = 'job_posts'

    id = Column(Integer, primary_key=True)
    title = Column(String(255), nullable=False)
    company = Column(String(255), nullable=False)
    location = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    salary = Column(String(255))
    requirements = Column(JSON)  # Store as JSON array
    benefits = Column(JSON)      # Store as JSON array
    contact = Column(JSON)       # Store as JSON object
    source = Column(String(50), default='unknown')
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    status = Column(String(20), default='active')

    def to_dict(self) -> Dict[str, Any]:
        """Convert model instance to dictionary"""
        return {
            'id': self.id,
            'title': self.title,
            'company': self.company,
            'location': self.location,
            'description': self.description,
            'salary': self.salary,
            'requirements': self.requirements,
            'benefits': self.benefits,
            'contact': self.contact,
            'source': self.source,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'status': self.status
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'JobPost':
        """Create model instance from dictionary"""
        if 'id' in data:
            del data['id']  # Remove id if present, let the database assign it
        return cls(**data)