from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.database import get_db
from backend.app.models import Admin, Student
from backend.app.schemas import AdminLoginRequest, StudentLoginRequest, TokenResponse
from backend.app.security import create_access_token, get_current_user, verify_password

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/admin/login", response_model=TokenResponse)
async def admin_login(payload: AdminLoginRequest, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Admin).where(Admin.username == payload.username.strip()))
    admin = result.scalar_one_or_none()
    if admin is None or not verify_password(payload.password, admin.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid admin username or password.",
        )

    token = create_access_token(subject=admin.username, role="admin", user_id=admin.id)
    return TokenResponse(
        access_token=token,
        role="admin",
        subject=admin.username,
        name="Librarian Admin",
    )


@router.post("/student/login", response_model=TokenResponse)
async def student_login(payload: StudentLoginRequest, db: AsyncSession = Depends(get_db)):
    uid = payload.university_id.strip()
    result = await db.execute(
        select(Student).where(func.lower(Student.university_id) == uid.lower())
    )
    student = result.scalar_one_or_none()
    if student is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="University ID not found in the registered student list.",
        )

    token = create_access_token(
        subject=student.university_id,
        role="student",
        user_id=student.id,
        extra={"name": student.name, "department": student.department},
    )
    return TokenResponse(
        access_token=token,
        role="student",
        subject=student.university_id,
        name=student.name,
    )


@router.get("/me")
async def auth_me(user: dict = Depends(get_current_user)):
    return {
        "subject": user.get("sub"),
        "role": user.get("role"),
        "user_id": user.get("uid"),
        "name": user.get("name"),
        "department": user.get("department"),
    }
