from tortoise import fields, models
from tortoise.contrib.pydantic import pydantic_model_creator


class Student(models.Model):
    id = fields.IntField(pk=True)
    student_id = fields.CharField(max_length=20, unique=True, description="学号")
    name = fields.CharField(max_length=50, description="姓名")
    gender = fields.CharField(max_length=10, description="性别")
    age = fields.IntField(description="年龄")
    grade = fields.CharField(max_length=20, description="年级")
    major = fields.CharField(max_length=50, description="专业")
    email = fields.CharField(max_length=100, null=True, description="邮箱")
    phone = fields.CharField(max_length=20, null=True, description="电话")
    created_at = fields.DatetimeField(auto_now_add=True)
    updated_at = fields.DatetimeField(auto_now=True)

    class Meta:
        table = "students"
        table_description = "学生表"

    def __str__(self):
        return f"{self.name}({self.student_id})"


Student_Pydantic = pydantic_model_creator(Student, name="Student")
StudentIn_Pydantic = pydantic_model_creator(Student, name="StudentIn", exclude_readonly=True)