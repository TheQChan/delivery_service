from fastapi import Depends, Request
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.services.package_service import PackageService, SessionService
from app.services.currency_service import CurrencyService


def get_package_service(db: Session = Depends(get_db)) -> PackageService:
    """Зависимость для получения сервиса посылок"""
    return PackageService(db)


def get_currency_service() -> CurrencyService:
    """Зависимость для получения сервиса валют"""
    return CurrencyService()


def get_session_id(request: Request) -> str:
    """Получение ID сессии из запроса"""
    session_id = request.cookies.get("session_id")
    if not session_id:
        session_id = SessionService.generate_session_id()
        request.cookies["session_id"] = session_id
    return session_id
