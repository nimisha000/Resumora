from sqlalchemy import (
    Column,
    Integer,
    Text,
    DateTime,
    ForeignKey
)

from datetime import datetime

from app.config.database import Base


class ParsedResume(Base):
    __tablename__ = "parsed_resumes"

    id = Column(Integer, primary_key=True, index=True)

    resume_id = Column(
        Integer,
        ForeignKey("resumes.id")
    )

    summary = Column(Text)

    skills = Column(Text)

    experience = Column(Text)

    education = Column(Text)

    achievements = Column(Text)

    created_at = Column(
        DateTime,
        default=datetime.utcnow
    )