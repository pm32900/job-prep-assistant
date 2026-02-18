from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import time

from app.config import settings
from app.utils.logger import setup_logging, get_logger
from app.database import verify_database_connection

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan context manager for startup/shutdown events.
    - Startup: initialize logging, verify config
    - Shutdown: cleanup resources
    """
    # --- Startup ---
    setup_logging(debug=settings.DEBUG)
    logger.info(
        "Starting %s v%s",
        settings.APP_NAME,
        settings.APP_VERSION,
    )
    logger.info("Debug mode: %s", settings.DEBUG)
    logger.info("OpenAI configured: %s", settings.OPENAI_API_KEY is not None)

    if not verify_database_connection():
        logger.warning("Database unavailable - some features will not work")

    yield

    if not verify_database_connection():
        logger.warning("Database unavailable - some features will not work")

    # --- Shutdown ---
    logger.info("Shutting down %s", settings.APP_NAME)


def create_app() -> FastAPI:
    """
    Application factory pattern.
    Creates and configures the FastAPI instance.
    """
    app = FastAPI(
        title=settings.APP_NAME,
        version=settings.APP_VERSION,
        description="Personalized interview preparation assistant with AI-powered feedback",
        docs_url="/docs",
        redoc_url="/redoc",
        lifespan=lifespan,
    )

    # --- CORS Middleware ---
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.ALLOWED_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # --- Request Logging Middleware ---
    @app.middleware("http")
    async def log_requests(request: Request, call_next):
        start_time = time.time()
        response = await call_next(request)
        duration_ms = round((time.time() - start_time) * 1000, 2)

        logger.info(
            "%s %s → %s (%sms)",
            request.method,
            request.url.path,
            response.status_code,
            duration_ms,
        )
        return response

    # --- Global Exception Handler ---
    @app.exception_handler(Exception)
    async def global_exception_handler(request: Request, exc: Exception):
        logger.error(
            "Unhandled exception: %s",
            str(exc),
            exc_info=True,
            extra={"extra_fields": {"path": request.url.path, "method": request.method}},
        )
        return JSONResponse(
            status_code=500,
            content={
                "detail": "Internal server error",
                "type": "server_error",
            },
        )

    # --- Health Check ---
    @app.get("/health", tags=["system"])
    async def health_check():
        return {
            "status": "healthy",
            "app": settings.APP_NAME,
            "version": settings.APP_VERSION,
        }

    # --- Register Routers (uncomment as we build them) ---
    # from app.routers import auth, prep_plans, questions, practice, progress
    # app.include_router(auth.router, prefix="/api/v1/auth", tags=["auth"])
    # app.include_router(prep_plans.router, prefix="/api/v1/plans", tags=["prep-plans"])
    # app.include_router(questions.router, prefix="/api/v1/questions", tags=["questions"])
    # app.include_router(practice.router, prefix="/api/v1/practice", tags=["practice"])
    # app.include_router(progress.router, prefix="/api/v1/progress", tags=["progress"])

    return app


app = create_app()