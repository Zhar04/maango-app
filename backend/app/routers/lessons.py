"""Lesson CRUD endpoints."""

from fastapi import APIRouter, Depends, HTTPException, status

from app.db.firebase import get_db
from app.schemas.lesson import LessonCreate, LessonUpdate, LessonResponse
from app.services import lesson_service

router = APIRouter(prefix="/lessons", tags=["Lessons"])


@router.get("/", response_model=list[LessonResponse])
async def list_lessons(db=Depends(get_db)):
    return await lesson_service.list_lessons(db)


@router.get("/{lesson_id}", response_model=LessonResponse)
async def get_lesson(lesson_id: str, db=Depends(get_db)):
    lesson = await lesson_service.get_lesson(db, lesson_id)
    if not lesson:
        raise HTTPException(status_code=404, detail="Lesson not found")
    return lesson


@router.post("/", status_code=status.HTTP_201_CREATED)
async def create_lesson(body: LessonCreate, db=Depends(get_db)):
    data = body.model_dump(exclude_none=True)
    doc_id = await lesson_service.create_lesson(db, data)
    return {"id": doc_id, "message": "Lesson created"}


@router.patch("/{lesson_id}")
async def update_lesson(lesson_id: str, body: LessonUpdate, db=Depends(get_db)):
    updates = body.model_dump(exclude_none=True)
    if not updates:
        raise HTTPException(status_code=400, detail="No fields to update")
    success = await lesson_service.update_lesson(db, lesson_id, updates)
    if not success:
        raise HTTPException(status_code=404, detail="Lesson not found")
    return {"message": "Lesson updated"}


@router.delete("/{lesson_id}")
async def delete_lesson(lesson_id: str, db=Depends(get_db)):
    success = await lesson_service.delete_lesson(db, lesson_id)
    if not success:
        raise HTTPException(status_code=404, detail="Lesson not found")
    return {"message": "Lesson deleted"}


@router.delete("/")
async def delete_all_lessons(db=Depends(get_db)):
    count = await lesson_service.delete_all_lessons(db)
    return {"message": f"Deleted {count} lessons"}
