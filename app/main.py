from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import logging
from app.core.config import settings
from app.api.routes import router
from app.core.database import engine
from app.domain.models import Base

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.PROJECT_NAME,
    description="API для службы международной доставки",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router, prefix=settings.API_V1_STR)


@app.middleware("http")
async def session_middleware(request: Request, call_next):
    """Middleware для управления сессиями"""
    response = await call_next(request)

    if "session_id" not in request.cookies:
        from app.services.package_service import SessionService

        session_id = SessionService.generate_session_id()
        response.set_cookie(
            key="session_id",
            value=session_id,
            max_age=settings.SESSION_EXPIRE_MINUTES * 60,
            httponly=True,
        )

    return response


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Глобальный обработчик исключений"""
    logging.error(f"Необработанное исключение: {exc}")
    return JSONResponse(
        status_code=500, content={"detail": "Внутренняя ошибка сервера"}
    )


@app.get("/")
async def root():
    """Корневой эндпоинт"""
    return {
        "message": "Добро пожаловать в API службы доставки",
        "docs": "/docs",
        "version": "1.0.0",
    }


@app.get("/health")
async def health_check():
    """Проверка здоровья сервиса"""
    return {"status": "healthy"}
