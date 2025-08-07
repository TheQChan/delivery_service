from app.core.celery_app import celery_app
from app.core.database import SessionLocal
from app.services.package_service import PackageService
from app.services.currency_service import CurrencyService
import logging

logger = logging.getLogger(__name__)


@celery_app.task
def calculate_delivery_costs():
    """Периодическая задача для расчета стоимости доставки"""
    try:
        db = SessionLocal()
        package_service = PackageService(db)

        updated_count = (
            package_service.process_packages_without_delivery_cost()
        )

        logger.info(f"Обновлено {updated_count} посылок")

        return {"updated_count": updated_count, "status": "success"}

    except Exception as e:
        logger.error(f"Ошибка при расчете стоимости доставки: {e}")
        return {"error": str(e), "status": "error"}

    finally:
        db.close()


@celery_app.task
def refresh_currency_rate():
    """Задача для обновления курса валюты"""
    try:
        currency_service = CurrencyService()
        success = currency_service.refresh_usd_rate()

        if success:
            logger.info("Курс доллара успешно обновлен")
            return {"status": "success", "message": "Курс обновлен"}
        else:
            logger.warning("Не удалось обновить курс доллара")
            return {"status": "error", "message": "Не удалось обновить курс"}

    except Exception as e:
        logger.error(f"Ошибка при обновлении курса валюты: {e}")
        return {"status": "error", "error": str(e)}


@celery_app.task
def calculate_single_package_delivery_cost(package_id: int):
    """Задача для расчета стоимости доставки одной посылки"""
    try:
        db = SessionLocal()
        package_service = PackageService(db)

        success = package_service.update_package_delivery_cost(package_id)

        if success:
            logger.info(
                f"Стоимость доставки для посылки {package_id} рассчитана"
            )
            return {"package_id": package_id, "status": "success"}
        else:
            logger.warning(f"Посылка {package_id} не найдена")
            return {"package_id": package_id, "status": "not_found"}

    except Exception as e:
        logger.error(
            f"Ошибка при расчете стоимости для посылки {package_id}: {e}"
        )
        return {"package_id": package_id, "status": "error", "error": str(e)}

    finally:
        db.close()
