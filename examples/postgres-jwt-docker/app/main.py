from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.auth import routes as auth_routes
from app.config import settings
from app.errors import add_exception_handlers
from app.routers import health

app = FastAPI(
    title="postgres-jwt-docker",
    description="",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

add_exception_handlers(app)

app.include_router(health.router)

app.include_router(auth_routes.router, prefix="/auth", tags=["auth"])
