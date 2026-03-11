"""
API v1 Router — Gom tất cả endpoint v1 vào đây.
"""
from fastapi import APIRouter

from app.api.v1.endpoints import chat, health

router = APIRouter(prefix="/v1")

# Include sub-routers
router.include_router(chat.router, tags=["Chat"])
router.include_router(health.router, tags=["Health"])
