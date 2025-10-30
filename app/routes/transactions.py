from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from .. import schemas, crud, models
from ..database import SessionLocal
from ..auth.jwt_bearer import JWTBearer
from datetime import date


router = APIRouter(prefix="/transactions", tags=["transactions"])




def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()




# Helper to extract user id from token payload
def get_current_user_id(token_payload: dict = Depends(JWTBearer())):
    return int(token_payload.get("sub"))

@router.post("/", response_model=schemas.TransactionOut)
def create_transaction(
    transaction: schemas.TransactionCreate,
    current_user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    return crud.create_transaction(db, current_user_id, transaction)

@router.get("/", response_model=List[schemas.TransactionOut])
def get_transactions(
    skip: int = 0,
    limit: int = 100,
    current_user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    return crud.get_transactions(db, current_user_id, skip, limit)

@router.get("/{transaction_id}", response_model=schemas.TransactionOut)
def get_transaction(
    transaction_id: int,
    current_user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    transaction = crud.get_transaction(db, current_user_id, transaction_id)
    if not transaction:
        raise HTTPException(status_code=404, detail="Transaction not found")
    return transaction

@router.put("/{transaction_id}", response_model=schemas.TransactionOut)
def update_transaction(
    transaction_id: int,
    transaction_update: schemas.TransactionUpdate,
    current_user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    transaction = crud.get_transaction(db, current_user_id, transaction_id)
    if not transaction:
        raise HTTPException(status_code=404, detail="Transaction not found")
    return crud.update_transaction(db, transaction, transaction_update)

@router.delete("/{transaction_id}")
def delete_transaction(
    transaction_id: int,
    current_user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    transaction = crud.get_transaction(db, current_user_id, transaction_id)
    if not transaction:
        raise HTTPException(status_code=404, detail="Transaction not found")
    crud.delete_transaction(db, transaction)
    return {"message": "Transaction deleted successfully"}

@router.get("/summary/", response_model=schemas.SummaryOut)
def get_summary(
    current_user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    return crud.get_summary(db, current_user_id)

@router.get("/filter/", response_model=List[schemas.TransactionOut])
def filter_transactions(
    type: Optional[models.TransactionType] = None,
    category: Optional[str] = None,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    current_user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    return crud.filter_transactions(db, current_user_id, type, category, start_date, end_date)