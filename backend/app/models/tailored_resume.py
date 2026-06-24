from sqlalchemy import (
    Column,
    Integer,
    Text,
    DateTime,
    ForeignKey,
    Float,
    String
)

from datetime import datetime

from app.config.database import Base


class TailoredResume(Base):
    __tablename__ = "tailored_resumes"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(Integer, ForeignKey("users.id"))

    resume_id = Column(Integer, ForeignKey("resumes.id"))

    # Version history
    version_number = Column(Integer)

    # Job Description used
    job_description = Column(Text)

    # ATS comparison
    original_ats_score = Column(Float)

    tailored_ats_score = Column(Float)

    # AI generated content
    tailored_summary = Column(Text)

    tailored_skills = Column(Text)

    # Generated PDF
    generated_pdf_path = Column(String)

    created_at = Column(DateTime, default=datetime.utcnow)