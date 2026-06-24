from fastapi import FastAPI

from app.routes.auth import router as auth_router
from app.routes.resume import router as resume_router

app = FastAPI(
    title="Resumora API",
    version="1.0.0"
)

app.include_router(auth_router, prefix="/auth", tags=["Authentication"])
app.include_router(resume_router, prefix="/resume", tags=["Resume"])


@app.get("/")
def home():
    return {"message": "Welcome to Resumora API"}