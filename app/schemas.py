from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List, Union
from datetime import date
from enum import Enum


class TransactionType(str, Enum):
    income = "income"
    expense = "expense"


# User schemas
class UserCreate(BaseModel):
    name: str = Field(..., min_length=1)
    email: EmailStr
    password: str = Field(..., min_length=6)


class UserOut(BaseModel):
    id: int
    name: str
    email: EmailStr

    class Config:
        from_attributes = True


class UserLogin(BaseModel):
    email: EmailStr
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


# Transaction schemas
class TransactionBase(BaseModel):
    title: str
    amount: float
    category: Optional[str] = None
    date: Optional[str] = Field(default=None, description="Transaction date in YYYY-MM-DD format")
    type: TransactionType


class TransactionCreate(TransactionBase):
    pass


class TransactionUpdate(BaseModel):
    title: Optional[str]
    amount: Optional[float]
    category: Optional[str]
    date: Optional[date]
    type: Optional[TransactionType]


class TransactionOut(BaseModel):
    id: int
    user_id: int
    title: str
    amount: float
    category: Optional[str] = None
    date: Optional[str] = None
    type: TransactionType

    class Config:
        from_attributes = True


class SummaryOut(BaseModel):
    total_income: float
    total_expense: float
    balance: float