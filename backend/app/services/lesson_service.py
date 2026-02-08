"""Lesson service — CRUD against Firestore."""

import logging

logger = logging.getLogger(__name__)
COLLECTION = "lessons"


async def list_lessons(db) -> list[dict]:
    docs = db.collection(COLLECTION).order_by("createdAt", direction="DESCENDING").stream()
    return [{"id": doc.id, **doc.to_dict()} for doc in docs]


async def get_lesson(db, lesson_id: str):
    doc = db.collection(COLLECTION).document(lesson_id).get()
    if not doc.exists:
        return None
    return {"id": doc.id, **doc.to_dict()}


async def create_lesson(db, data: dict) -> str:
    from google.cloud.firestore import SERVER_TIMESTAMP
    data["createdAt"] = SERVER_TIMESTAMP
    data["status"] = data.get("status", "scheduled")
    ref = db.collection(COLLECTION).add(data)
    doc_id = ref[1].id
    logger.info(f"Created lesson {doc_id}")
    return doc_id


async def update_lesson(db, lesson_id: str, updates: dict) -> bool:
    doc_ref = db.collection(COLLECTION).document(lesson_id)
    if not doc_ref.get().exists:
        return False
    doc_ref.update(updates)
    return True


async def delete_lesson(db, lesson_id: str) -> bool:
    doc_ref = db.collection(COLLECTION).document(lesson_id)
    if not doc_ref.get().exists:
        return False
    doc_ref.delete()
    return True


async def delete_all_lessons(db) -> int:
    docs = db.collection(COLLECTION).stream()
    count = 0
    for doc in docs:
        doc.reference.delete()
        count += 1
    return count
