"""Assessment CRUD endpoints."""

from fastapi import APIRouter, Depends, HTTPException, status

from app.db.firebase import get_db
from app.schemas.assessment import AssessmentCreate, AssessmentResponse
from app.services import assessment_service

router = APIRouter(prefix="/assessments", tags=["Assessments"])


@router.get("/", response_model=list[AssessmentResponse])
async def list_assessments(db=Depends(get_db)):
    return await assessment_service.list_assessments(db)


@router.get("/{assessment_id}", response_model=AssessmentResponse)
async def get_assessment(assessment_id: str, db=Depends(get_db)):
    assessment = await assessment_service.get_assessment(db, assessment_id)
    if not assessment:
        raise HTTPException(status_code=404, detail="Assessment not found")
    return assessment


@router.post("/", status_code=status.HTTP_201_CREATED)
async def create_assessment(body: AssessmentCreate, db=Depends(get_db)):
    data = body.model_dump(exclude_none=True)
    doc_id = await assessment_service.create_assessment(db, data)
    return {"id": doc_id, "message": "Assessment saved"}


@router.delete("/{assessment_id}")
async def delete_assessment(assessment_id: str, db=Depends(get_db)):
    success = await assessment_service.delete_assessment(db, assessment_id)
    if not success:
        raise HTTPException(status_code=404, detail="Assessment not found")
    return {"message": "Assessment deleted"}


@router.delete("/")
async def delete_all_assessments(db=Depends(get_db)):
    count = await assessment_service.delete_all_assessments(db)
    return {"message": f"Deleted {count} assessments"}
