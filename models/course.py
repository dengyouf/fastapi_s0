from tortoise import fields, models
from tortoise.contrib.pydantic import pydantic_model_creator


class Course(models.Model):
    id = fields.IntField(pk=True)
    course_code = fields.CharField(max_length=20, unique=True, description="课程代码")
    course_name = fields.CharField(max_length=100, description="课程名称")
    credit = fields.FloatField(description="学分")
    hours = fields.IntField(description="学时")
    teacher = fields.CharField(max_length=50, description="授课教师")
    semester = fields.CharField(max_length=20, description="学期")
    description = fields.TextField(null=True, description="课程描述")
    created_at = fields.DatetimeField(auto_now_add=True)
    updated_at = fields.DatetimeField(auto_now=True)

    class Meta:
        table = "courses"
        table_description = "课程表"

    def __str__(self):
        return f"{self.course_name}({self.course_code})"


Course_Pydantic = pydantic_model_creator(Course, name="Course")
CourseIn_Pydantic = pydantic_model_creator(Course, name="CourseIn", exclude_readonly=True)