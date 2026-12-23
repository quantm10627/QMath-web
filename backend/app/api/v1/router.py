from fastapi import APIRouter

from app.api.v1 import admin, auth, exams, learn, parent, practice, rewards, tutor

api_router = APIRouter()
api_router.include_router(auth.router)
api_router.include_router(learn.router)
api_router.include_router(practice.router)
api_router.include_router(rewards.router)
api_router.include_router(exams.router)
api_router.include_router(tutor.router)
api_router.include_router(parent.router)
api_router.include_router(admin.router)
