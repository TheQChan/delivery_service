import os
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.core.database import Base, get_db
from app.domain.models import PackageType

SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
TestingSessionLocal = sessionmaker(
    autocommit=False, autoflush=False, bind=engine
)

# ======================== Fixtures ==============================


@pytest.fixture(scope="session")
def setup_database():
    """Создает и удаляет тестовую БД один раз за сессию тестов"""
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)
    if os.path.exists("test.db"):
        os.remove("test.db")


@pytest.fixture
def db_session(setup_database):
    """Фикстура для работы с тестовой БД"""
    connection = engine.connect()
    transaction = connection.begin()
    session = TestingSessionLocal(bind=connection)

    yield session

    session.close()
    transaction.rollback()
    connection.close()


@pytest.fixture
def client(db_session):
    """Фикстура TestClient с подменой зависимости БД"""

    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        c.cookies.set("session_id", "test-session-id")
        yield c
    app.dependency_overrides.clear()


@pytest.fixture
def sample_package_types(db_session):
    """Фикстура с тестовыми типами посылок"""
    package_types = [
        PackageType(name="одежда", description="Одежда"),
        PackageType(name="электроника", description="Электроника"),
        PackageType(name="разное", description="Разное"),
    ]
    db_session.add_all(package_types)
    db_session.commit()
    return package_types


# ======================= TESTS ==============================


class TestPackageTypes:
    def test_get_package_types(self, client, sample_package_types):
        response = client.get("/api/v1/package-types/")
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 3
        assert {pt["name"] for pt in data} == {
            "одежда",
            "электроника",
            "разное",
        }


class TestPackages:
    def test_create_package(self, client, sample_package_types):
        package_data = {
            "name": "Тестовая посылка",
            "weight": 2.5,
            "content_value_usd": 100.0,
            "package_type_id": 1,
        }
        response = client.post("/api/v1/packages/", json=package_data)
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == package_data["name"]

    def test_get_empty_packages(self, client):
        response = client.get("/api/v1/packages/")
        assert response.status_code == 200
        assert response.json()["packages"] == []

    def test_create_and_get_package(self, client, sample_package_types):
        create_resp = client.post(
            "/api/v1/packages/",
            json={
                "name": "Тест",
                "weight": 1.5,
                "content_value_usd": 50.0,
                "package_type_id": 1,
            },
        )
        assert create_resp.status_code == 200

        package_id = create_resp.json()["id"]

        get_resp = client.get(f"/api/v1/packages/{package_id}")
        assert get_resp.status_code == 200
        assert get_resp.json()["id"] == package_id

    def test_invalid_package_data(self, client, sample_package_types):
        response = client.post(
            "/api/v1/packages/",
            json={
                "name": "Тест",
                "weight": -1,
                "content_value_usd": 50.0,
                "package_type_id": 1,
            },
        )
        assert response.status_code == 422

    def test_nonexistent_package(self, client):
        response = client.get("/api/v1/packages/999")
        assert response.status_code == 404


class TestTasks:
    def test_trigger_delivery_cost_calculation(self, client):
        response = client.post("/api/v1/tasks/calculate-delivery-costs/")
        assert response.status_code == 200
        assert "task_id" in response.json()["data"]

    def test_trigger_currency_refresh(self, client):
        response = client.post("/api/v1/tasks/refresh-currency/")
        assert response.status_code == 200
        assert "task_id" in response.json()["data"]
