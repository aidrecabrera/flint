from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.auth import routes as auth_routes
from app.config import settings
from app.errors import add_exception_handlers
from app.observability import configure_logging, request_context_middleware
from app.routers import health

configure_logging()

app = FastAPI(
    title=settings.APP_NAME,
    description="",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.BACKEND_CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.middleware("http")(request_context_middleware)
add_exception_handlers(app)

app.include_router(health.router, prefix="/health")

app.include_router(
    auth_routes.router,
    prefix=f"{settings.API_V1_PREFIX}/auth",
    tags=["auth"],
)
