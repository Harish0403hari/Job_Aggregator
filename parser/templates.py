from pydantic import BaseModel, Field
from typing import List, Optional, Dict
from datetime import datetime

class JobTemplate(BaseModel):
    """Pydantic model for job posting data"""
    title: str
    company: str
    location: str
    description: str
    salary: Optional[str] = None
    requirements: List[str] = Field(default_factory=list)
    benefits: List[str] = Field(default_factory=list)
    contact: Dict[str, str] = Field(default_factory=dict)
    source: str = "unknown"
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    status: str = "active"
    
    class Config:
        allow_population_by_field_name = True
        
    def to_dict(self) -> dict:
        """Convert model to dictionary"""
        return self.dict(by_alias=True)
    
    @classmethod
    def from_dict(cls, data: dict) -> 'JobTemplate':
        """Create model from dictionary"""
        return cls(**data)