#!/usr/bin/env python3
"""
Скрипт для инициализации базы данных
"""

import sys
import os

# Добавляем корневую директорию в путь
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.scripts.init_db import init_package_types
from app.core.database import engine
from app.domain.models import Base


def main():
    """Основная функция инициализации"""
    print("Создание таблиц в базе данных...")
    Base.metadata.create_all(bind=engine)
    print("Таблицы созданы успешно!")

    print("Инициализация типов посылок...")
    init_package_types()
    print("Инициализация завершена!")


if __name__ == "__main__":
    main()
