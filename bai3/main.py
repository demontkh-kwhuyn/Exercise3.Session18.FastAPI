from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

import models
from database import engine, get_db
import schemas

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Rikkei Education Course Management API")

@app.get("/courses/{course_id}/students", response_model=schemas.CourseStudentsResponse)
def get_students_by_course(course_id: int, db: Session = Depends(get_db)):
   
    course = db.query(models.Course).filter(models.Course.id == course_id).first()
    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Khóa học không tồn tại"
        )

    students = (
        db.query(models.Student)
        .join(models.Enrollment, models.Student.id == models.Enrollment.student_id)
        .filter(models.Enrollment.course_id == course_id)
        .filter(models.Enrollment.status.in_(["STUDYING", "COMPLETED"]))
        .filter(models.Student.status == "ACTIVE")
        .distinct()
        .order_by(models.Student.full_name.asc())
        .all()
    )

    return {
        "course_id": course.id,
        "course_name": course.name,
        "total_students": len(students),
        "students": students
    }