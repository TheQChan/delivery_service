from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base


class PackageType(Base):
    """Модель типа посылки"""

    __tablename__ = "package_types"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), unique=True, nullable=False, index=True)
    description = Column(String(200))

    packages = relationship("Package", back_populates="package_type")


class Package(Base):
    """Модель посылки"""

    __tablename__ = "packages"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    weight = Column(Float, nullable=False)
    content_value_usd = Column(Float, nullable=False)
    delivery_cost_rub = Column(Float, nullable=True)
    session_id = Column(String(100), nullable=False, index=True)
    package_type_id = Column(
        Integer, ForeignKey("package_types.id"), nullable=False
    )
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    package_type = relationship("PackageType", back_populates="packages")
