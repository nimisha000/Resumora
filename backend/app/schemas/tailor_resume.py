from pydantic import BaseModel


class TailorResumeRequest(BaseModel):
    resume_id: int
    job_description: str