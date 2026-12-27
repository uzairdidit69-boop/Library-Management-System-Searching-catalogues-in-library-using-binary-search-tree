from datetime import UTC, datetime
import math

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.bst import BookBST, BSTBookPayload
from backend.app.config import get_settings
from backend.app.models import Book, Loan
from backend.app.schemas import LoanOut


async def build_bst_from_db(session: AsyncSession) -> BookBST:
    """Load all books from the database and insert them into a BookBST."""
    result = await session.execute(select(Book).order_by(Book.id.asc()))
    books = result.scalars().all()
    bst = BookBST()
    for b in books:
        bst.insert(
            BSTBookPayload(
                id=b.id,
                title=b.title,
                author=b.author,
                isbn=b.isbn,
                category=b.category,
                quantity=b.quantity,
            )
        )
    return bst


def calculate_fine(due_at: datetime, reference_time: datetime | None = None) -> tuple[bool, float]:
    """Return (is_overdue, fine_amount) based on due_at vs reference_time (UTC)."""
    now = reference_time or datetime.now(UTC)
    due = due_at if due_at.tzinfo is not None else due_at.replace(tzinfo=UTC)
    ref = now if now.tzinfo is not None else now.replace(tzinfo=UTC)
    if ref <= due:
        return False, 0.0
    overdue_seconds = (ref - due).total_seconds()
    overdue_days = math.ceil(overdue_seconds / 86400)
    fine_per_day = get_settings().FINE_PER_DAY
    return True, round(overdue_days * fine_per_day, 2)


def serialize_loan(loan: Loan) -> LoanOut:
    ref = loan.returned_at or datetime.now(UTC)
    is_overdue, est_fine = calculate_fine(loan.due_at, ref)
    fine_amount = loan.fine_amount if loan.returned_at is not None else est_fine
    return LoanOut(
        id=loan.id,
        student_id=loan.student_id,
        university_id=loan.student.university_id,
        student_name=loan.student.name,
        book_id=loan.book_id,
        book_title=loan.book.title,
        issued_at=loan.issued_at,
        due_at=loan.due_at,
        returned_at=loan.returned_at,
        fine_amount=fine_amount,
        fine_paid=loan.fine_paid,
        is_overdue=is_overdue,
        estimated_fine=est_fine,
    )
