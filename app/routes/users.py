from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from .. import schemas, crud
from ..database import SessionLocal
from ..auth.jwt_handler import create_access_token
from datetime import timedelta


router = APIRouter(prefix="/auth", tags=["auth"])




def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()




@router.post("/signup", response_model=schemas.UserOut)
def signup(user: schemas.UserCreate, db: Session = Depends(get_db)):
    existing = crud.get_user_by_email(db, user.email)
    if existing:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already registered")
    created = crud.create_user(db, user)
    return created




@router.post("/login", response_model=schemas.Token)
def login(form_data: schemas.UserLogin, db: Session = Depends(get_db)):
    user = crud.authenticate_user(db, form_data.email, form_data.password)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    token_data = {"sub": str(user.id), "email": user.email}
    access_token = create_access_token(data=token_data, expires_delta=timedelta(hours=24))
    return {"access_token": access_token, "token_type": "bearer"}