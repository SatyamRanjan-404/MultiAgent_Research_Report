from sqlalchemy import Column, String, Text, DateTime, JSON
from sqlalchemy.sql import func
from db import Base

class ReportJob(Base):
    __tablename__ = "report_jobs"

    id = Column(String, primary_key=True)
    query = Column(String, nullable=False)
    status = Column(String, default="started") # started, finished, failed
    final_report = Column(Text, nullable=True)
    citations = Column(JSON, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

from pgvector.sqlalchemy import Vector

class DocumentChunk(Base):
    __tablename__ = "document_chunks"
    id = Column(String, primary_key=True)
    job_id = Column(String, index=True)
    source_url = Column(String)
    content = Column(Text)
    embedding = Column(Vector(768)) # 768 for gemini text-embedding, adjust if using another model

