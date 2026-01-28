from tortoise import fields, models
from tortoise.contrib.pydantic import pydantic_model_creator


class Score(models.Model):
    id = fields.IntField(pk=True)
    student = fields.ForeignKeyField("models.Student", related_name="scores")
    course = fields.ForeignKeyField("models.Course", related_name="scores")
    score = fields.FloatField(description="成绩")
    exam_date = fields.DateField(description="考试日期")
    exam_type = fields.CharField(max_length=20, description="考试类型")  # 期中/期末/平时
    remark = fields.TextField(null=True, description="备注")
    created_at = fields.DatetimeField(auto_now_add=True)
    updated_at = fields.DatetimeField(auto_now=True)

    class Meta:
        table = "scores"
        table_description = "成绩表"
        unique_together = (("student", "course", "exam_type"),)

    def __str__(self):
        return f"{self.student.name} - {self.course.course_name}: {self.score}"


Score_Pydantic = pydantic_model_creator(Score, name="Score")
ScoreIn_Pydantic = pydantic_model_creator(Score, name="ScoreIn", exclude_readonly=True)