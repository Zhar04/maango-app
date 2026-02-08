"""Assessment service — CRUD against Firestore."""

import logging
from datetime import datetime, timezone, timedelta

logger = logging.getLogger(__name__)
COLLECTION = "assessments"


async def list_assessments(db) -> list[dict]:
    docs = db.collection(COLLECTION).order_by("date", direction="DESCENDING").stream()
    return [{"id": doc.id, **doc.to_dict()} for doc in docs]


async def get_assessment(db, assessment_id: str):
    doc = db.collection(COLLECTION).document(assessment_id).get()
    if not doc.exists:
        return None
    return {"id": doc.id, **doc.to_dict()}


async def create_assessment(db, data: dict) -> str:
    from google.cloud.firestore import SERVER_TIMESTAMP
    data["date"] = SERVER_TIMESTAMP
    data["exportExpiry"] = (datetime.now(timezone.utc) + timedelta(hours=24)).isoformat()
    ref = db.collection(COLLECTION).add(data)
    doc_id = ref[1].id
    logger.info(f"Created assessment {doc_id}")
    return doc_id


async def delete_assessment(db, assessment_id: str) -> bool:
    doc_ref = db.collection(COLLECTION).document(assessment_id)
    if not doc_ref.get().exists:
        return False
    doc_ref.delete()
    return True


async def delete_all_assessments(db) -> int:
    docs = db.collection(COLLECTION).stream()
    count = 0
    for doc in docs:
        doc.reference.delete()
        count += 1
    return count
