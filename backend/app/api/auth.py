from fastapi import APIRouter, Depends, HTTPException, status, Response
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.db_models import Investigator
from app.models.schemas import LoginRequest, InvestigatorResponse
from app.core.security import verify_password, create_access_token
from app.core.deps import get_current_investigator

router = APIRouter()

@router.post("/auth/login")
def login(request: LoginRequest, response: Response, db: Session = Depends(get_db)):
    investigator = db.query(Investigator).filter(Investigator.email == request.email).first()
    if not investigator or not verify_password(request.password, investigator.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
        )
    
    access_token = create_access_token(data={"sub": investigator.email})
    
    # Set httponly cookie
    response.set_cookie(
        key="access_token",
        value=access_token,
        httponly=True,
        secure=False, # True in prod with HTTPS
        samesite="lax",
        max_age=60*60*24*7 # 7 days
    )
    
    return {"message": "Logged in successfully"}

@router.post("/auth/logout")
def logout(response: Response):
    response.delete_cookie(key="access_token")
    return {"message": "Logged out successfully"}

@router.get("/auth/me", response_model=InvestigatorResponse)
def read_users_me(current_investigator: Investigator = Depends(get_current_investigator)):
    return current_investigator
