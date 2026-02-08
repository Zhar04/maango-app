"""Firebase Admin SDK initialization."""

import firebase_admin
from firebase_admin import credentials, firestore

from app.config import get_settings

_initialized = False


def init_firebase() -> None:
    global _initialized
    if _initialized:
        return
    settings = get_settings()
    cred = credentials.Certificate(settings.firebase_credentials_path)
    firebase_admin.initialize_app(cred, {"projectId": settings.firebase_project_id})
    _initialized = True


def get_firestore_client():
    init_firebase()
    return firestore.client()


def get_db():
    return get_firestore_client()
