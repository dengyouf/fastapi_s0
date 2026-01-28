from fastapi import APIRouter, Depends, HTTPException, Query, status
from tortoise.expressions import Q
from typing import List, Optional

from models.student import Student, Student_Pydantic, StudentIn_Pydantic
from schemas.student import StudentUpdate, StudentListResponse

router = APIRouter(prefix="/api/students", tags=["学生管理"])

# 注意：response_model 改为 Student_Pydantic
@router.post("/", response_model=Student_Pydantic, status_code=status.HTTP_201_CREATED)
async def create_student(student: StudentIn_Pydantic):  # 使用 StudentIn_Pydantic
    # 检查学号是否已存在
    if await Student.filter(student_id=student.student_id).exists():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="学号已存在"
        )

    student_obj = await Student.create(**student.model_dump())
    return await Student_Pydantic.from_tortoise_orm(student_obj)

@router.get("/", response_model=StudentListResponse)
async def get_students(
        skip: int = Query(0, ge=0),
        limit: int = Query(10, ge=1, le=100),
        name: Optional[str] = None,
        student_id: Optional[str] = None,
        grade: Optional[str] = None,
        major: Optional[str] = None
):
    query = Student.all()

    if name:
        query = query.filter(name__icontains=name)
    if student_id:
        query = query.filter(student_id__icontains=student_id)
    if grade:
        query = query.filter(grade=grade)
    if major:
        query = query.filter(major__icontains=major)

    total = await query.count()
    students = await query.offset(skip).limit(limit).order_by("-created_at")

    return {
        "total": total,
        "students": [await Student_Pydantic.from_tortoise_orm(s) for s in students]
    }

# 注意：这里也改为 Student_Pydantic
@router.get("/{student_id}", response_model=Student_Pydantic)
async def get_student(student_id: int):
    student = await Student.get_or_none(id=student_id)
    if not student:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="学生不存在"
        )
    return await Student_Pydantic.from_tortoise_orm(student)  # 改为 Student_Pydantic

@router.put("/{student_id}", response_model=Student_Pydantic)
async def update_student(student_id: int, student_update: StudentUpdate):
    student = await Student.get_or_none(id=student_id)
    if not student:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="学生不存在"
        )

    update_data = student_update.dict(exclude_unset=True)
    if update_data:
        await student.update_from_dict(update_data)
        await student.save()

    return await Student_Pydantic.from_tortoise_orm(student)  # 改为 Student_Pydantic