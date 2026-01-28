from fastapi import APIRouter, Depends, HTTPException, Query, status
from tortoise.expressions import Q
from typing import List, Optional

from models.course import Course
from schemas.course import CourseCreate, CourseUpdate, CourseResponse, CourseListResponse

router = APIRouter(prefix="/api/courses", tags=["课程管理"])


@router.post("/", response_model=CourseResponse, status_code=status.HTTP_201_CREATED)
async def create_course(course: CourseCreate):
    # 检查课程代码是否已存在
    if await Course.filter(course_code=course.course_code).exists():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="课程代码已存在"
        )

    course_obj = await Course.create(**course.dict())
    return await CourseResponse.from_tortoise_orm(course_obj)


@router.get("/", response_model=CourseListResponse)
async def get_courses(
        skip: int = Query(0, ge=0),
        limit: int = Query(10, ge=1, le=100),
        course_name: Optional[str] = None,
        course_code: Optional[str] = None,
        teacher: Optional[str] = None,
        semester: Optional[str] = None
):
    query = Course.all()

    if course_name:
        query = query.filter(course_name__icontains=course_name)
    if course_code:
        query = query.filter(course_code__icontains=course_code)
    if teacher:
        query = query.filter(teacher__icontains=teacher)
    if semester:
        query = query.filter(semester=semester)

    total = await query.count()
    courses = await query.offset(skip).limit(limit).order_by("-created_at")

    return {
        "total": total,
        "courses": [await CourseResponse.from_tortoise_orm(c) for c in courses]
    }


@router.get("/{course_id}", response_model=CourseResponse)
async def get_course(course_id: int):
    course = await Course.get_or_none(id=course_id)
    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="课程不存在"
        )
    return await CourseResponse.from_tortoise_orm(course)


@router.put("/{course_id}", response_model=CourseResponse)
async def update_course(course_id: int, course_update: CourseUpdate):
    course = await Course.get_or_none(id=course_id)
    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="课程不存在"
        )

    update_data = course_update.dict(exclude_unset=True)
    if update_data:
        await course.update_from_dict(update_data)
        await course.save()

    return await CourseResponse.from_tortoise_orm(course)


@router.delete("/{course_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_course(course_id: int):
    course = await Course.get_or_none(id=course_id)
    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="课程不存在"
        )

    # 检查是否有成绩记录
    score_count = await course.scores.count()
    if score_count > 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="无法删除有成绩记录的课程"
        )

    await course.delete()
    return None