from fastapi import APIRouter

from app.api import analysis, devices, users

api_router = APIRouter()
api_router.include_router(users.router)
api_router.include_router(devices.router)
api_router.include_router(analysis.router)
