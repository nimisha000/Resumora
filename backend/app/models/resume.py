from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Float
from datetime import datetime

from app.config.database import Base


class Resume(Base):
    __tablename__ = "resumes"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(Integer, ForeignKey("users.id"))
    
    file_path = Column(String, nullable=True)
    filename = Column(String, nullable=False)
    file_type = Column(String, nullable=False)

    extracted_text = Column(Text)

    # ✅ AI FEATURES
    email = Column(String, nullable=True)
    phone = Column(String, nullable=True)
    skills = Column(Text, nullable=True)

    ats_score = Column(Float, nullable=True)
    feedback = Column(Text, nullable=True)
    role_suggestion = Column(String, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)

    