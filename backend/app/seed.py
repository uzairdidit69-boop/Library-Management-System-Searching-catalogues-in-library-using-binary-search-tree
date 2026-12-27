from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.config import get_settings
from backend.app.models import Admin, Book, Student
from backend.app.security import hash_password

DEFAULT_STUDENTS = [
    ("UNI-2026-001", "Aarav Sharma", "Computer Science"),
    ("UNI-2026-002", "Zoya Khan", "Software Engineering"),
    ("UNI-2026-003", "Liam Chen", "Data Science"),
    ("UNI-2026-004", "Maya Patel", "Information Technology"),
]

DEFAULT_BOOKS = [
    ("Introduction to Algorithms", "Thomas H. Cormen", "978-0262046305", "Algorithms", 4),
    ("Clean Code", "Robert C. Martin", "978-0132350884", "Software Engineering", 3),
    ("Data Structures and Algorithms in Python", "Michael T. Goodrich", "978-1118290279", "DSA", 5),
    ("Designing Data-Intensive Applications", "Martin Kleppmann", "978-1449373320", "Systems", 2),
    ("Operating System Concepts", "Abraham Silberschatz", "978-1119800361", "Operating Systems", 3),
    ("Artificial Intelligence: A Modern Approach", "Stuart Russell", "978-0134610993", "AI", 2),
    ("Computer Networking: A Top-Down Approach", "James F. Kurose", "978-0136681557", "Networking", 1),
    ("The Pragmatic Programmer", "David Thomas", "978-0135957059", "Software Engineering", 0),
]


async def seed_initial_data(session: AsyncSession) -> None:
    """Seed default admin, valid university student IDs, and initial BST book catalogue if empty."""
    settings = get_settings()

    admin_exists = (await session.execute(select(Admin).limit(1))).scalar_one_or_none()
    if admin_exists is None:
        session.add(
            Admin(
                username=settings.ADMIN_USERNAME,
                password_hash=hash_password(settings.ADMIN_PASSWORD),
            )
        )

    student_exists = (await session.execute(select(Student).limit(1))).scalar_one_or_none()
    if student_exists is None:
        for uid, name, dept in DEFAULT_STUDENTS:
            session.add(Student(university_id=uid, name=name, department=dept))

    book_exists = (await session.execute(select(Book).limit(1))).scalar_one_or_none()
    if book_exists is None:
        for title, author, isbn, category, qty in DEFAULT_BOOKS:
            session.add(
                Book(title=title, author=author, isbn=isbn, category=category, quantity=qty)
            )

    await session.commit()
