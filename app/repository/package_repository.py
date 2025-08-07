from sqlalchemy.orm import Session
from sqlalchemy import and_
from typing import List, Optional
from app.domain.models import Package, PackageType
from app.domain.schemas import PackageFilter


class PackageRepository:
    """Репозиторий для работы с посылками"""

    def __init__(self, db: Session):
        self.db = db

    def create_package(self, package_data: dict) -> Package:
        """Создание новой посылки"""
        package = Package(**package_data)
        self.db.add(package)
        self.db.commit()
        self.db.refresh(package)
        return package

    def get_package_by_id(
        self, package_id: int, session_id: str
    ) -> Optional[Package]:
        """Получение посылки по ID и сессии"""
        return (
            self.db.query(Package)
            .filter(
                and_(
                    Package.id == package_id, Package.session_id == session_id
                )
            )
            .first()
        )

    def get_packages_by_session(
        self, session_id: str, package_filter: PackageFilter
    ) -> tuple[List[Package], int]:
        """Получение списка посылок с фильтрацией и пагинацией"""
        query = self.db.query(Package).filter(Package.session_id == session_id)

        if package_filter.package_type_id:
            query = query.filter(
                Package.package_type_id == package_filter.package_type_id
            )

        if package_filter.has_delivery_cost is not None:
            if package_filter.has_delivery_cost:
                query = query.filter(Package.delivery_cost_rub.isnot(None))
            else:
                query = query.filter(Package.delivery_cost_rub.is_(None))

        total = query.count()

        offset = (package_filter.page - 1) * package_filter.size
        packages = query.offset(offset).limit(package_filter.size).all()

        return packages, total

    def get_packages_without_delivery_cost(self) -> List[Package]:
        """Получение посылок без рассчитанной стоимости доставки"""
        return (
            self.db.query(Package)
            .filter(Package.delivery_cost_rub.is_(None))
            .all()
        )

    def update_delivery_cost(
        self, package_id: int, delivery_cost: float
    ) -> bool:
        """Обновление стоимости доставки для посылки"""
        package = (
            self.db.query(Package).filter(Package.id == package_id).first()
        )
        if package:
            package.delivery_cost_rub = delivery_cost
            self.db.commit()
            return True
        return False

    def bulk_update_delivery_costs(
        self, updates: List[tuple[int, float]]
    ) -> int:
        """Массовое обновление стоимости доставки"""
        updated_count = 0
        for package_id, delivery_cost in updates:
            if self.update_delivery_cost(package_id, delivery_cost):
                updated_count += 1
        return updated_count


class PackageTypeRepository:
    """Репозиторий для работы с типами посылок"""

    def __init__(self, db: Session):
        self.db = db

    def get_all_package_types(self) -> List[PackageType]:
        """Получение всех типов посылок"""
        return self.db.query(PackageType).all()

    def get_package_type_by_id(self, type_id: int) -> Optional[PackageType]:
        """Получение типа посылки по ID"""
        return (
            self.db.query(PackageType)
            .filter(PackageType.id == type_id)
            .first()
        )

    def create_package_type(self, type_data: dict) -> PackageType:
        """Создание нового типа посылки"""
        package_type = PackageType(**type_data)
        self.db.add(package_type)
        self.db.commit()
        self.db.refresh(package_type)
        return package_type
