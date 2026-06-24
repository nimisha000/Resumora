from app.config.database import Base, engine

from app.models.user import User
from app.models.resume import Resume
from app.models.tailored_resume import TailoredResume

print("Creating tables...")

Base.metadata.create_all(bind=engine)

print("Done!")