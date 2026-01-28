from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime, date


class ScoreBase(BaseModel):
    student_id: int = Field(..., description="学生ID")
    course_id: int = Field(..., description="课程ID")
    score: float = Field(..., ge=0, le=100, description="成绩")
    exam_date: date = Field(..., description="考试日期")
    exam_type: str = Field(..., description="考试类型")
    remark: Optional[str] = None


class ScoreCreate(ScoreBase):
    pass


class ScoreUpdate(BaseModel):
    score: Optional[float] = None
    exam_date: Optional[date] = None
    exam_type: Optional[str] = None
    remark: Optional[str] = None


class ScoreResponse(ScoreBase):
    id: int
    student_name: str
    course_name: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ScoreListResponse(BaseModel):
    total: int
    scores: list[ScoreResponse]


class StudentScoreStat(BaseModel):
    student_id: int
    student_name: str
    student_id_code: str
    average_score: float
    total_credits: float
    gpa: float
    total_courses: int
    passed_courses: int
    failed_courses: int


class CourseScoreStat(BaseModel):
    course_id: int
    course_name: str
    course_code: str
    average_score: float
    highest_score: float
    lowest_score: float
    pass_rate: float
    total_students: int
    passed_students: int
    failed_students: int