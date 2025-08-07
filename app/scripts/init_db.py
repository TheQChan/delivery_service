from app.core.database import SessionLocal
from app.domain.models import PackageType


def init_package_types():
    """Инициализация типов посылок"""
    db = SessionLocal()
    try:
        existing_types = db.query(PackageType).count()
        if existing_types > 0:
            print("Типы посылок уже существуют")
            return

        package_types = [
            PackageType(
                name="одежда", description="Одежда и текстильные изделия"
            ),
            PackageType(
                name="электроника",
                description="Электронные устройства и гаджеты",
            ),
            PackageType(name="разное", description="Прочие товары"),
        ]

        for package_type in package_types:
            db.add(package_type)

        db.commit()
        print("Типы посылок успешно созданы")

    except Exception as e:
        print(f"Ошибка при создании типов посылок: {e}")
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    init_package_types()
