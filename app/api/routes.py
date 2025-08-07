from fastapi import APIRouter, Depends, HTTPException, Query
from typing import List, Optional
from app.api.dependencies import get_package_service, get_session_id
from app.services.package_service import PackageService
from app.domain.schemas import (
    PackageCreate,
    PackageResponse,
    PackageListResponse,
    PackageFilter,
    PackageTypeResponse,
    SuccessResponse,
)
from app.tasks.delivery_tasks import (
    calculate_delivery_costs,
    refresh_currency_rate,
)

router = APIRouter()


@router.post(
    "/packages/",
    response_model=PackageResponse,
    summary="Зарегистрировать посылку",
)
async def create_package(
    package_data: PackageCreate,
    package_service: PackageService = Depends(get_package_service),
    session_id: str = Depends(get_session_id),
):
    """
    Регистрация новой посылки.

    - **name**: Название посылки
    - **weight**: Вес в кг
    - **content_value_usd**: Стоимость содержимого в долларах
    - **package_type_id**: ID типа посылки
    """
    try:
        package = package_service.create_package(package_data, session_id)
        return package
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Внутренняя ошибка сервера {e}"
        )


@router.get(
    "/package-types/",
    response_model=List[PackageTypeResponse],
    summary="Получить все типы посылок",
)
async def get_package_types(
    package_service: PackageService = Depends(get_package_service),
):
    """Получение всех типов посылок с их ID"""
    package_types = package_service.get_all_package_types()
    return package_types


@router.get(
    "/packages/",
    response_model=PackageListResponse,
    summary="Получить список своих посылок",
)
async def get_packages(
    package_type_id: Optional[int] = Query(
        None, description="Фильтр по типу посылки"
    ),
    has_delivery_cost: Optional[bool] = Query(
        None, description="Фильтр по наличию рассчитанной стоимости"
    ),
    page: int = Query(1, ge=1, description="Номер страницы"),
    size: int = Query(10, ge=1, le=100, description="Размер страницы"),
    package_service: PackageService = Depends(get_package_service),
    session_id: str = Depends(get_session_id),
):
    """
    Получение списка посылок пользователя с пагинацией и фильтрацией.

    - **package_type_id**: Фильтр по типу посылки
    - **has_delivery_cost**: Фильтр по наличию рассчитанной стоимости
    - **page**: Номер страницы
    - **size**: Размер страницы
    """
    package_filter = PackageFilter(
        package_type_id=package_type_id,
        has_delivery_cost=has_delivery_cost,
        page=page,
        size=size,
    )

    return package_service.get_packages_by_session(session_id, package_filter)


@router.get(
    "/packages/{package_id}",
    response_model=PackageResponse,
    summary="Получить данные о посылке по ID",
)
async def get_package(
    package_id: int,
    package_service: PackageService = Depends(get_package_service),
    session_id: str = Depends(get_session_id),
):
    """
    Получение данных о посылке по её ID.

    - **package_id**: ID посылки
    """
    package = package_service.get_package_by_id(package_id, session_id)
    if not package:
        raise HTTPException(status_code=404, detail="Посылка не найдена")
    return package


@router.post(
    "/tasks/calculate-delivery-costs/",
    response_model=SuccessResponse,
    summary="Запустить расчет стоимости доставки (для отладки)",
)
async def trigger_calculate_delivery_costs():
    """
    Принудительный запуск задачи расчета стоимости доставки.
    Используется для отладки и тестирования.
    """
    task = calculate_delivery_costs.delay()
    return SuccessResponse(
        message="Задача расчета стоимости доставки запущена",
        data={"task_id": task.id},
    )


@router.post(
    "/tasks/refresh-currency/",
    response_model=SuccessResponse,
    summary="Обновить курс валюты (для отладки)",
)
async def trigger_refresh_currency():
    """
    Принудительное обновление курса валюты.
    Используется для отладки и тестирования.
    """
    task = refresh_currency_rate.delay()
    return SuccessResponse(
        message="Задача обновления курса валюты запущена",
        data={"task_id": task.id},
    )
