from sqlalchemy.orm import Session
from passlib.context import CryptContext
from . import schemas, models
from datetime import date
from typing import Optional

pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")

# User helpers
def get_user_by_email(db: Session, email: str):
    return db.query(models.User).filter(models.User.email == email).first()

def create_user(db: Session, user: schemas.UserCreate):
    hashed_password = pwd_context.hash(user.password)
    db_user = models.User(
        name=user.name,
        email=user.email,
        hashed_password=hashed_password
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

def authenticate_user(db: Session, email: str, password: str):
    user = get_user_by_email(db, email)
    if not user:
        return None
    if not pwd_context.verify(password, user.hashed_password):
        return None
    return user

# Transaction helpers
def create_transaction(db: Session, user_id: int, tx: schemas.TransactionCreate):
    if tx.date:
        try:
            tx_date = date.fromisoformat(tx.date)
        except ValueError:
            tx_date = date.today()
    else:
        tx_date = date.today()
    
    db_tx = models.Transaction(
        title=tx.title,
        amount=tx.amount,
        category=tx.category,
        date=tx_date,
        type=tx.type,
        user_id=user_id,
    )
    db.add(db_tx)
    db.commit()
    db.refresh(db_tx)
    # Convert date to string for response
    if db_tx.date:
        db_tx.date = db_tx.date.isoformat()
    return db_tx

def get_transactions(db: Session, user_id: int, skip: int = 0, limit: int = 100):
    transactions = db.query(models.Transaction).filter(models.Transaction.user_id == user_id).order_by(models.Transaction.date.desc()).offset(skip).limit(limit).all()
    # Convert date objects to strings for API response
    for tx in transactions:
        if tx.date:
            tx.date = tx.date.isoformat()
    return transactions

def get_transaction(db: Session, user_id: int, tx_id: int):
    tx = db.query(models.Transaction).filter(models.Transaction.user_id == user_id, models.Transaction.id == tx_id).first()
    if tx and tx.date:
        tx.date = tx.date.isoformat()
    return tx

def update_transaction(db: Session, db_tx: models.Transaction, tx_update: schemas.TransactionUpdate):
    for field, value in tx_update.dict(exclude_unset=True).items():
        if field == 'date' and isinstance(value, str):
            try:
                value = date.fromisoformat(value)
            except ValueError:
                value = date.today()
        setattr(db_tx, field, value)
    db.add(db_tx)
    db.commit()
    db.refresh(db_tx)
    # Convert date to string for response
    if db_tx.date:
        db_tx.date = db_tx.date.isoformat()
    return db_tx

def delete_transaction(db: Session, db_tx: models.Transaction):
    db.delete(db_tx)
    db.commit()
    return True

def get_summary(db: Session, user_id: int):
    total_income = db.query(models.Transaction).filter(models.Transaction.user_id == user_id, models.Transaction.type == models.TransactionType.income).with_entities(models.Transaction.amount).all()
    total_expense = db.query(models.Transaction).filter(models.Transaction.user_id == user_id, models.Transaction.type == models.TransactionType.expense).with_entities(models.Transaction.amount).all()

    sum_income = sum([a[0] for a in total_income]) if total_income else 0.0
    sum_expense = sum([a[0] for a in total_expense]) if total_expense else 0.0
    return {"total_income": float(sum_income), "total_expense": float(sum_expense), "balance": float(sum_income - sum_expense)}

def filter_transactions(db: Session, user_id: int, type: Optional[models.TransactionType] = None, category: Optional[str] = None, start_date: Optional[date] = None, end_date: Optional[date] = None):
    q = db.query(models.Transaction).filter(models.Transaction.user_id == user_id)
    if type:
        q = q.filter(models.Transaction.type == type)
    if category:
        q = q.filter(models.Transaction.category == category)
    if start_date:
        q = q.filter(models.Transaction.date >= start_date)
    if end_date:
        q = q.filter(models.Transaction.date <= end_date)
    return q.order_by(models.Transaction.date.desc()).all()