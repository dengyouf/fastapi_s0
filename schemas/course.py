from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class CourseBase(BaseModel):
    course_code: str = Field(..., description="课程代码")
    course_name: str = Field(..., description="课程名称")
    credit: float = Field(..., description="学分")
    hours: int = Field(..., description="学时")
    teacher: str = Field(..., description="授课教师")
    semester: str = Field(..., description="学期")
    description: Optional[str] = None


class CourseCreate(CourseBase):
    pass


class CourseUpdate(BaseModel):
    course_name: Optional[str] = None
    credit: Optional[float] = None
    hours: Optional[int] = None
    teacher: Optional[str] = None
    semester: Optional[str] = None
    description: Optional[str] = None


class CourseResponse(CourseBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class CourseListResponse(BaseModel):
    total: int
    courses: list[CourseResponse]