from app.config.database import engine, Base

from app.models.user import User
from app.models.resume import Resume
from app.models.tailored_resume import TailoredResume
from app.models.parsed_resume import ParsedResume

Base.metadata.create_all(bind=engine)

print("Database tables created successfully!")