from fastapi import APIRouter, Depends, HTTPException, Query, status
from tortoise.expressions import Q
from typing import List, Optional
from datetime import date

from models.score import Score
from models.student import Student
from models.course import Course
from schemas.score import (
    ScoreCreate, ScoreUpdate, ScoreResponse, ScoreListResponse,
    StudentScoreStat, CourseScoreStat
)

router = APIRouter(prefix="/api/scores", tags=["成绩管理"])


@router.post("/", response_model=ScoreResponse, status_code=status.HTTP_201_CREATED)
async def create_score(score: ScoreCreate):
    # 检查学生是否存在
    student = await Student.get_or_none(id=score.student_id)
    if not student:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="学生不存在"
        )

    # 检查课程是否存在
    course = await Course.get_or_none(id=score.course_id)
    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="课程不存在"
        )

    # 检查是否已有同类型的成绩记录
    existing_score = await Score.filter(
        student_id=score.student_id,
        course_id=score.course_id,
        exam_type=score.exam_type
    ).first()

    if existing_score:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="该类型成绩已存在"
        )

    score_obj = await Score.create(
        student=student,
        course=course,
        score=score.score,
        exam_date=score.exam_date,
        exam_type=score.exam_type,
        remark=score.remark
    )

    # 获取带关联数据的响应
    score_obj = await Score.get(id=score_obj.id).prefetch_related("student", "course")
    response_data = await ScoreResponse.from_tortoise_orm(score_obj)
    response_data.student_name = student.name
    response_data.course_name = course.course_name

    return response_data


@router.get("/", response_model=ScoreListResponse)
async def get_scores(
        skip: int = Query(0, ge=0),
        limit: int = Query(10, ge=1, le=100),
        student_id: Optional[int] = None,
        course_id: Optional[int] = None,
        exam_type: Optional[str] = None,
        semester: Optional[str] = None,
        min_score: Optional[float] = Query(None, ge=0, le=100),
        max_score: Optional[float] = Query(None, ge=0, le=100)
):
    query = Score.all().prefetch_related("student", "course")

    if student_id:
        query = query.filter(student_id=student_id)
    if course_id:
        query = query.filter(course_id=course_id)
    if exam_type:
        query = query.filter(exam_type=exam_type)
    if semester:
        query = query.filter(course__semester=semester)
    if min_score is not None:
        query = query.filter(score__gte=min_score)
    if max_score is not None:
        query = query.filter(score__lte=max_score)

    total = await query.count()
    scores = await query.offset(skip).limit(limit).order_by("-exam_date")

    response_scores = []
    for score in scores:
        response_data = await ScoreResponse.from_tortoise_orm(score)
        response_data.student_name = score.student.name
        response_data.course_name = score.course.course_name
        response_scores.append(response_data)

    return {
        "total": total,
        "scores": response_scores
    }


@router.get("/student/{student_id}/stats", response_model=StudentScoreStat)
async def get_student_score_stats(student_id: int):
    student = await Student.get_or_none(id=student_id)
    if not student:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="学生不存在"
        )

    # 获取学生所有成绩
    scores = await Score.filter(student_id=student_id).prefetch_related("course")

    if not scores:
        return StudentScoreStat(
            student_id=student.id,
            student_name=student.name,
            student_id_code=student.student_id,
            average_score=0,
            total_credits=0,
            gpa=0,
            total_courses=0,
            passed_courses=0,
            failed_courses=0
        )

    total_score = 0
    total_credits = 0
    total_courses = len(set([score.course_id for score in scores]))
    passed_courses = 0
    failed_courses = 0

    # 按课程分组计算
    course_scores = {}
    for score in scores:
        if score.course_id not in course_scores:
            course_scores[score.course_id] = {
                'scores': [],
                'credit': score.course.credit
            }
        course_scores[score.course_id]['scores'].append(score.score)

    for course_id, data in course_scores.items():
        # 计算课程平均分
        course_avg = sum(data['scores']) / len(data['scores'])
        total_score += course_avg * data['credit']
        total_credits += data['credit']

        if course_avg >= 60:
            passed_courses += 1
        else:
            failed_courses += 1

    average_score = total_score / total_credits if total_credits > 0 else 0
    gpa = (average_score / 100) * 4.0  # 简单GPA计算

    return StudentScoreStat(
        student_id=student.id,
        student_name=student.name,
        student_id_code=student.student_id,
        average_score=round(average_score, 2),
        total_credits=round(total_credits, 2),
        gpa=round(gpa, 2),
        total_courses=total_courses,
        passed_courses=passed_courses,
        failed_courses=failed_courses
    )


@router.get("/course/{course_id}/stats", response_model=CourseScoreStat)
async def get_course_score_stats(course_id: int):
    course = await Course.get_or_none(id=course_id)
    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="课程不存在"
        )

    scores = await Score.filter(course_id=course_id)

    if not scores:
        return CourseScoreStat(
            course_id=course.id,
            course_name=course.course_name,
            course_code=course.course_code,
            average_score=0,
            highest_score=0,
            lowest_score=0,
            pass_rate=0,
            total_students=0,
            passed_students=0,
            failed_students=0
        )

    score_values = [score.score for score in scores]
    average_score = sum(score_values) / len(score_values)
    highest_score = max(score_values)
    lowest_score = min(score_values)

    passed_students = sum(1 for score in score_values if score >= 60)
    total_students = len(score_values)
    failed_students = total_students - passed_students
    pass_rate = (passed_students / total_students) * 100 if total_students > 0 else 0

    return CourseScoreStat(
        course_id=course.id,
        course_name=course.course_name,
        course_code=course.course_code,
        average_score=round(average_score, 2),
        highest_score=round(highest_score, 2),
        lowest_score=round(lowest_score, 2),
        pass_rate=round(pass_rate, 2),
        total_students=total_students,
        passed_students=passed_students,
        failed_students=failed_students
    )


@router.put("/{score_id}", response_model=ScoreResponse)
async def update_score(score_id: int, score_update: ScoreUpdate):
    score = await Score.get_or_none(id=score_id).prefetch_related("student", "course")
    if not score:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="成绩记录不存在"
        )

    update_data = score_update.dict(exclude_unset=True)
    if update_data:
        await score.update_from_dict(update_data)
        await score.save()

    response_data = await ScoreResponse.from_tortoise_orm(score)
    response_data.student_name = score.student.name
    response_data.course_name = score.course.course_name

    return response_data


@router.delete("/{score_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_score(score_id: int):
    score = await Score.get_or_none(id=score_id)
    if not score:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="成绩记录不存在"
        )

    await score.delete()
    return None