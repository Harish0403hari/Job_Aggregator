from typing import Optional, List, Dict, Any
from pymongo import MongoClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from config import DB_TYPE, MONGODB_URI, POSTGRES_URI
from .models import JobPost, Base

class DatabaseManager:
    def __init__(self):
        self.db_type = DB_TYPE
        if self.db_type == "mongodb":
            self.client = MongoClient(MONGODB_URI)
            self.db = self.client.get_database()
            self.collection = self.db.job_posts
        else:
            self.engine = create_engine(POSTGRES_URI)
            Base.metadata.create_all(self.engine)
            Session = sessionmaker(bind=self.engine)
            self.session = Session()

    async def insert_job(self, job_data: Dict[str, Any]) -> str:
        """Insert a new job posting"""
        if self.db_type == "mongodb":
            result = self.collection.insert_one(job_data)
            return str(result.inserted_id)
        else:
            job_post = JobPost(**job_data)
            self.session.add(job_post)
            self.session.commit()
            return str(job_post.id)

    async def get_job(self, job_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve a job posting by ID"""
        if self.db_type == "mongodb":
            result = self.collection.find_one({"_id": job_id})
            return result if result else None
        else:
            job_post = self.session.query(JobPost).filter(JobPost.id == job_id).first()
            return job_post.to_dict() if job_post else None

    async def update_job(self, job_id: str, job_data: Dict[str, Any]) -> bool:
        """Update a job posting"""
        if self.db_type == "mongodb":
            result = self.collection.update_one(
                {"_id": job_id},
                {"$set": job_data}
            )
            return result.modified_count > 0
        else:
            job_post = self.session.query(JobPost).filter(JobPost.id == job_id).first()
            if job_post:
                for key, value in job_data.items():
                    setattr(job_post, key, value)
                self.session.commit()
                return True
            return False

    async def delete_job(self, job_id: str) -> bool:
        """Delete a job posting"""
        if self.db_type == "mongodb":
            result = self.collection.delete_one({"_id": job_id})
            return result.deleted_count > 0
        else:
            job_post = self.session.query(JobPost).filter(JobPost.id == job_id).first()
            if job_post:
                self.session.delete(job_post)
                self.session.commit()
                return True
            return False

    async def list_jobs(self, filters: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """List job postings with optional filters"""
        if self.db_type == "mongodb":
            cursor = self.collection.find(filters or {})
            return list(cursor)
        else:
            query = self.session.query(JobPost)
            if filters:
                for key, value in filters.items():
                    query = query.filter(getattr(JobPost, key) == value)
            return [job.to_dict() for job in query.all()]

    def close(self):
        """Close database connection"""
        if self.db_type == "mongodb":
            self.client.close()
        else:
            self.session.close()
            self.engine.dispose()