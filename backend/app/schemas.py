from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class AdminLoginRequest(BaseModel):
    username: str = Field(..., min_length=1, max_length=64)
    password: str = Field(..., min_length=1, max_length=128)


class StudentLoginRequest(BaseModel):
    university_id: str = Field(..., min_length=1, max_length=64)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    role: str
    subject: str
    name: str | None = None


class BookCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    author: str = Field(default="Unknown", max_length=150)
    isbn: str = Field(default="", max_length=32)
    category: str = Field(default="General", max_length=80)
    quantity: int = Field(default=1, ge=0)


class BookUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    author: str | None = Field(default=None, max_length=150)
    isbn: str | None = Field(default=None, max_length=32)
    category: str | None = Field(default=None, max_length=80)
    quantity: int | None = Field(default=None, ge=0)


class BookOut(BaseModel):
    id: int
    title: str
    author: str
    isbn: str
    category: str
    quantity: int


class BSTSearchStep(BaseModel):
    node_title: str
    comparison: str
    direction: str


class BSTSearchResponse(BaseModel):
    found: bool
    available: bool
    message: str
    book: BookOut | None = None
    trace: list[BSTSearchStep] = []


class BSTTreeResponse(BaseModel):
    total_books: int
    inorder: list[BookOut]
    tree: dict[str, Any] | None


class StudentCreate(BaseModel):
    university_id: str = Field(..., min_length=1, max_length=64)
    name: str = Field(..., min_length=1, max_length=120)
    department: str = Field(default="Computer Science", max_length=120)


class StudentOut(BaseModel):
    id: int
    university_id: str
    name: str
    department: str


class IssueBookRequest(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)


class LoanOut(BaseModel):
    id: int
    student_id: int
    university_id: str
    student_name: str
    book_id: int
    book_title: str
    issued_at: datetime
    due_at: datetime
    returned_at: datetime | None
    fine_amount: float
    fine_paid: bool
    is_overdue: bool
    estimated_fine: float
