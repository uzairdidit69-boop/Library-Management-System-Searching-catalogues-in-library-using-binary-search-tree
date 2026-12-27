from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.database import get_db
from backend.app.models import Student
from backend.app.schemas import StudentCreate, StudentOut
from backend.app.security import require_admin

router = APIRouter(prefix="/api/students", tags=["students"])


@router.get("", response_model=list[StudentOut])
async def list_students(
    db: AsyncSession = Depends(get_db),
    _: dict = Depends(require_admin),
):
    result = await db.execute(select(Student).order_by(Student.university_id.asc()))
    return [
        StudentOut(
            id=s.id,
            university_id=s.university_id,
            name=s.name,
            department=s.department,
        )
        for s in result.scalars().all()
    ]


@router.post("", response_model=StudentOut, status_code=status.HTTP_201_CREATED)
async def create_student(
    payload: StudentCreate,
    db: AsyncSession = Depends(get_db),
    _: dict = Depends(require_admin),
):
    uid = payload.university_id.strip()
    existing = await db.execute(
        select(Student).where(func.lower(Student.university_id) == uid.lower())
    )
    if existing.scalar_one_or_none() is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f'University ID "{uid}" is already registered.',
        )

    student = Student(
        university_id=uid,
        name=payload.name.strip(),
        department=payload.department.strip() or "Computer Science",
    )
    db.add(student)
    await db.commit()
    await db.refresh(student)
    return StudentOut(
        id=student.id,
        university_id=student.university_id,
        name=student.name,
        department=student.department,
    )


@router.delete("/{student_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_student(
    student_id: int,
    db: AsyncSession = Depends(get_db),
    _: dict = Depends(require_admin),
):
    student = (await db.execute(select(Student).where(Student.id == student_id))).scalar_one_or_none()
    if student is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Student not found.")
    await db.delete(student)
    await db.commit()
