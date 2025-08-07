from sqlalchemy.orm import Session
from typing import List, Optional
import uuid
from app.repository.package_repository import (
    PackageRepository,
    PackageTypeRepository,
)
from app.domain.schemas import (
    PackageCreate,
    PackageFilter,
    PackageListResponse,
)
from app.domain.models import Package, PackageType
from app.services.currency_service import CurrencyService
from app.core.config import settings


class PackageService:
    """Сервис для работы с посылками"""

    def __init__(self, db: Session):
        self.db = db
        self.package_repo = PackageRepository(db)
        self.package_type_repo = PackageTypeRepository(db)
        self.currency_service = CurrencyService()

    def create_package(
        self, package_data: PackageCreate, session_id: str
    ) -> Package:
        """Создание новой посылки"""
        package_type = self.package_type_repo.get_package_type_by_id(
            package_data.package_type_id
        )
        if not package_type:
            raise ValueError("Указанный тип посылки не существует")

        package_dict = package_data.model_dump()
        package_dict["session_id"] = session_id

        return self.package_repo.create_package(package_dict)

    def get_package_by_id(
        self, package_id: int, session_id: str
    ) -> Optional[Package]:
        """Получение посылки по ID"""
        return self.package_repo.get_package_by_id(package_id, session_id)

    def get_packages_by_session(
        self, session_id: str, package_filter: PackageFilter
    ) -> PackageListResponse:
        """Получение списка посылок с пагинацией"""
        packages, total = self.package_repo.get_packages_by_session(
            session_id, package_filter
        )

        pages = (total + package_filter.size - 1) // package_filter.size

        return PackageListResponse(
            packages=packages,
            total=total,
            page=package_filter.page,
            size=package_filter.size,
            pages=pages,
        )

    def get_all_package_types(self) -> List[PackageType]:
        """Получение всех типов посылок"""
        return self.package_type_repo.get_all_package_types()

    def calculate_delivery_cost(self, package: Package) -> float:
        """Расчет стоимости доставки для посылки"""
        usd_rate = self.currency_service.get_usd_rate()

        delivery_cost = (
            package.weight * settings.DELIVERY_WEIGHT_MULTIPLIER
            + package.content_value_usd * settings.DELIVERY_VALUE_MULTIPLIER
        ) * usd_rate

        return round(delivery_cost, 2)

    def update_package_delivery_cost(self, package_id: int) -> bool:
        """Обновление стоимости доставки для посылки"""
        package = (
            self.db.query(Package).filter(Package.id == package_id).first()
        )
        if not package:
            return False

        delivery_cost = self.calculate_delivery_cost(package)
        return self.package_repo.update_delivery_cost(
            package_id, delivery_cost
        )

    def process_packages_without_delivery_cost(self) -> int:
        """Обработка всех посылок без рассчитанной стоимости доставки"""
        packages = self.package_repo.get_packages_without_delivery_cost()
        updates = []

        for package in packages:
            delivery_cost = self.calculate_delivery_cost(package)
            updates.append((package.id, delivery_cost))

        return self.package_repo.bulk_update_delivery_costs(updates)


class SessionService:
    """Сервис для работы с сессиями"""

    @staticmethod
    def generate_session_id() -> str:
        """Генерация уникального ID сессии"""
        return str(uuid.uuid4())
