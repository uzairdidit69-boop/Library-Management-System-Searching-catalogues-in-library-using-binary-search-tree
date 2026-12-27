from datetime import UTC, datetime, timedelta

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from backend.app.database import Base, get_db
from backend.app.main import app
from backend.app.models import Book, Loan
from backend.app.seed import seed_initial_data


@pytest_asyncio.fixture
async def client_and_session():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", connect_args={"check_same_thread": False})
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    session_factory = async_sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)
    async with session_factory() as session:
        await seed_initial_data(session)

    async def override_get_db():
        async with session_factory() as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client, session_factory

    app.dependency_overrides.clear()
    await engine.dispose()


@pytest.mark.asyncio
async def test_admin_crud_and_student_bst_search_issue_return_flow(client_and_session):
    client, session_factory = client_and_session

    # 1. Admin login
    admin_res = await client.post("/api/auth/admin/login", json={"username": "admin", "password": "admin123"})
    assert admin_res.status_code == 200
    admin_token = admin_res.json()["access_token"]
    admin_headers = {"Authorization": f"Bearer {admin_token}"}

    # 2. Admin adds a new book
    add_res = await client.post(
        "/api/books",
        headers=admin_headers,
        json={
            "title": "Compilers: Principles, Techniques, and Tools",
            "author": "Alfred Aho",
            "isbn": "978-0321486813",
            "category": "Compilers",
            "quantity": 2,
        },
    )
    assert add_res.status_code == 201
    new_book_id = add_res.json()["id"]

    # 3. Admin updates book quantity & title
    upd_res = await client.put(
        f"/api/books/{new_book_id}",
        headers=admin_headers,
        json={"title": "Dragon Book (Compilers)", "quantity": 3},
    )
    assert upd_res.status_code == 200
    assert upd_res.json()["title"] == "Dragon Book (Compilers)"
    assert upd_res.json()["quantity"] == 3

    # 4. Invalid student ID rejected
    bad_student = await client.post("/api/auth/student/login", json={"university_id": "INVALID-999"})
    assert bad_student.status_code == 401

    # 5. Valid student login
    stu_res = await client.post("/api/auth/student/login", json={"university_id": "UNI-2026-001"})
    assert stu_res.status_code == 200
    stu_headers = {"Authorization": f"Bearer {stu_res.json()['access_token']}"}

    # 6. BST Search: not found
    miss = await client.get("/api/books/search", params={"title": "Quantum Basket Weaving"})
    assert miss.status_code == 200
    assert miss.json()["found"] is False
    assert miss.json()["message"] == "Book is not available in the library"

    # 7. BST Search: out of stock ("The Pragmatic Programmer" seeded with qty 0)
    oos = await client.get("/api/books/search", params={"title": "The Pragmatic Programmer"})
    assert oos.status_code == 200
    assert oos.json()["found"] is True
    assert oos.json()["available"] is False
    assert oos.json()["message"] == "This book is currently unavailable. Please try after some days."

    # 8. Issue max 2 books simultaneously
    issue1 = await client.post("/api/loans/issue", headers=stu_headers, json={"title": "Clean Code"})
    assert issue1.status_code == 201
    loan1_id = issue1.json()["id"]

    issue2 = await client.post("/api/loans/issue", headers=stu_headers, json={"title": "Dragon Book (Compilers)"})
    assert issue2.status_code == 201
    loan2_id = issue2.json()["id"]

    # 3rd simultaneous issue must fail
    issue3 = await client.post(
        "/api/loans/issue", headers=stu_headers, json={"title": "Introduction to Algorithms"}
    )
    assert issue3.status_code == 400
    assert "more than 2 books" in issue3.json()["detail"]

    # 9. Simulate overdue on loan1 and return -> fine must be calculated
    async with session_factory() as session:
        loan_row = (await session.execute(select(Loan).where(Loan.id == loan1_id))).scalar_one()
        loan_row.due_at = datetime.now(UTC) - timedelta(days=3)
        await session.commit()

    ret1 = await client.post(f"/api/loans/{loan1_id}/return", headers=stu_headers)
    assert ret1.status_code == 200
    assert ret1.json()["fine_amount"] >= 3.0
    assert ret1.json()["fine_paid"] is False

    # Return loan2 on time -> no fine
    ret2 = await client.post(f"/api/loans/{loan2_id}/return", headers=stu_headers)
    assert ret2.status_code == 200
    assert ret2.json()["fine_amount"] == 0.0

    # Admin deletes the created book
    del_res = await client.delete(f"/api/books/{new_book_id}", headers=admin_headers)
    assert del_res.status_code == 204
