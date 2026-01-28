from pydantic import BaseModel, Field
from typing import Optional, List
from models.student import Student_Pydantic  # 导入 Tortoise 模型

class StudentCreate(BaseModel):
    student_id: str = Field(..., description="学号")
    name: str = Field(..., description="姓名")
    gender: str = Field(..., description="性别")
    age: int = Field(..., description="年龄")
    grade: str = Field(..., description="年级")
    major: str = Field(..., description="专业")
    email: Optional[str] = None
    phone: Optional[str] = None

class StudentUpdate(BaseModel):
    name: Optional[str] = None
    gender: Optional[str] = None
    age: Optional[int] = None
    grade: Optional[str] = None
    major: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None

class StudentResponse(BaseModel):
    student_id: str
    name: str
    gender: str
    age: int
    grade: str
    major: str
    email: Optional[str] = None
    phone: Optional[str] = None
    id: int
    created_at: str
    updated_at: str

    class Config:
        from_attributes = True

# 修复：使用 Student_Pydantic 而不是 StudentResponse
class StudentListResponse(BaseModel):
    total: int
    students: List[Student_Pydantic]  # 关键：改为使用 Tortoise 模型