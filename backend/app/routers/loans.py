from datetime import UTC, datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from backend.app.config import get_settings
from backend.app.database import get_db
from backend.app.models import Book, Loan, Student
from backend.app.schemas import IssueBookRequest, LoanOut
from backend.app.security import get_current_user, require_admin, require_student
from backend.app.services import build_bst_from_db, calculate_fine, serialize_loan

router = APIRouter(prefix="/api/loans", tags=["loans"])


@router.post("/issue", response_model=LoanOut, status_code=status.HTTP_201_CREATED)
async def issue_book(
    payload: IssueBookRequest,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(require_student),
):
    """Issue a book to the authenticated student after searching in the BST."""
    settings = get_settings()
    student_id = int(user["uid"])

    student = (await db.execute(select(Student).where(Student.id == student_id))).scalar_one_or_none()
    if student is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Student record not found.")

    # Check simultaneous book limit (max 2)
    active_count = (
        await db.execute(
            select(func.count(Loan.id)).where(
                Loan.student_id == student_id,
                Loan.returned_at.is_(None),
            )
        )
    ).scalar_one()

    if active_count >= settings.MAX_BOOKS_PER_STUDENT:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"You cannot issue more than {settings.MAX_BOOKS_PER_STUDENT} books simultaneously.",
        )

    # Search book in BST
    bst = await build_bst_from_db(db)
    node, _ = bst.search(payload.title)
    if node is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Book is not available in the library",
        )

    if node.data.quantity <= 0:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This book is currently unavailable. Please try after some days.",
        )

    # Fetch DB row and decrement quantity
    book = (await db.execute(select(Book).where(Book.id == node.data.id))).scalar_one()
    if book.quantity <= 0:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This book is currently unavailable. Please try after some days.",
        )

    now = datetime.now(UTC)
    due = now + timedelta(days=settings.LOAN_DURATION_DAYS)
    book.quantity -= 1

    loan = Loan(
        student_id=student.id,
        book_id=book.id,
        issued_at=now,
        due_at=due,
        returned_at=None,
        fine_amount=0.0,
        fine_paid=False,
    )
    db.add(loan)
    await db.commit()

    refreshed = (
        await db.execute(
            select(Loan)
            .options(selectinload(Loan.student), selectinload(Loan.book))
            .where(Loan.id == loan.id)
        )
    ).scalar_one()
    return serialize_loan(refreshed)


@router.post("/{loan_id}/return", response_model=LoanOut)
async def return_book(
    loan_id: int,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """Return an issued book, increment stock, and compute any overdue fine."""
    result = await db.execute(
        select(Loan)
        .options(selectinload(Loan.student), selectinload(Loan.book))
        .where(Loan.id == loan_id)
    )
    loan = result.scalar_one_or_none()
    if loan is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Loan record not found.")

    if user.get("role") == "student" and loan.student_id != int(user["uid"]):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Cannot return another student's book.")

    if loan.returned_at is not None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Book has already been returned.")

    now = datetime.now(UTC)
    _, fine = calculate_fine(loan.due_at, now)

    loan.returned_at = now
    loan.fine_amount = fine
    loan.fine_paid = fine == 0.0
    loan.book.quantity += 1

    await db.commit()
    await db.refresh(loan)
    return serialize_loan(loan)


@router.post("/{loan_id}/pay-fine", response_model=LoanOut)
async def pay_fine(
    loan_id: int,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    result = await db.execute(
        select(Loan)
        .options(selectinload(Loan.student), selectinload(Loan.book))
        .where(Loan.id == loan_id)
    )
    loan = result.scalar_one_or_none()
    if loan is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Loan record not found.")

    if user.get("role") == "student" and loan.student_id != int(user["uid"]):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden.")

    loan.fine_paid = True
    await db.commit()
    await db.refresh(loan)
    return serialize_loan(loan)


@router.get("/my", response_model=list[LoanOut])
async def my_loans(
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(require_student),
):
    result = await db.execute(
        select(Loan)
        .options(selectinload(Loan.student), selectinload(Loan.book))
        .where(Loan.student_id == int(user["uid"]))
        .order_by(Loan.issued_at.desc())
    )
    return [serialize_loan(loan) for loan in result.scalars().all()]


@router.get("", response_model=list[LoanOut])
async def all_loans(
    db: AsyncSession = Depends(get_db),
    _: dict = Depends(require_admin),
):
    result = await db.execute(
        select(Loan)
        .options(selectinload(Loan.student), selectinload(Loan.book))
        .order_by(Loan.issued_at.desc())
    )
    return [serialize_loan(loan) for loan in result.scalars().all()]
