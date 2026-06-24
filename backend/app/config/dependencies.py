from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer

from app.config.database import SessionLocal
from app.services.auth_service import verify_token


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="/auth/login"
)


def get_current_user(
    token: str = Depends(oauth2_scheme)
):
    payload = verify_token(token)

    if payload is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token"
        )

    return {
        "id": payload["user_id"],
        "email": payload["email"]
    }