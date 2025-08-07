from pydantic import BaseModel, Field, field_validator, ConfigDict
from typing import Optional, List
from datetime import datetime


class PackageTypeBase(BaseModel):
    """Базовая схема типа посылки"""

    name: str = Field(..., min_length=1, max_length=50)
    description: Optional[str] = Field(None, max_length=200)


class PackageTypeCreate(PackageTypeBase):
    """Схема для создания типа посылки"""

    pass


class PackageTypeResponse(PackageTypeBase):
    """Схема ответа для типа посылки"""

    id: int

    model_config = ConfigDict(from_attributes=True)


class PackageBase(BaseModel):
    """Базовая схема посылки"""

    name: str = Field(..., min_length=1, max_length=100)
    weight: float = Field(..., gt=0, le=1000)
    content_value_usd: float = Field(..., gt=0)
    package_type_id: int = Field(..., gt=0)

    @field_validator("weight")
    def validate_weight(cls, v):
        if v <= 0:
            raise ValueError("Вес должен быть больше 0")
        if v > 1000:
            raise ValueError("Вес не может превышать 1000 кг")
        return v

    @field_validator("content_value_usd")
    def validate_content_value(cls, v):
        if v <= 0:
            raise ValueError("Стоимость должна быть больше 0")
        return v


class PackageCreate(PackageBase):
    """Схема для создания посылки"""

    pass


class PackageResponse(PackageBase):
    """Схема ответа для посылки"""

    id: int
    delivery_cost_rub: Optional[float] = None
    session_id: str
    created_at: datetime
    updated_at: Optional[datetime] = None
    package_type: PackageTypeResponse

    model_config = ConfigDict(from_attributes=True)


class PackageListResponse(BaseModel):
    """Схема для списка посылок с пагинацией"""

    packages: List[PackageResponse]
    total: int
    page: int
    size: int
    pages: int


class PackageFilter(BaseModel):
    """Схема фильтра для списка посылок"""

    package_type_id: Optional[int] = None
    has_delivery_cost: Optional[bool] = None
    page: int = Field(1, ge=1)
    size: int = Field(10, ge=1, le=100)


class ErrorResponse(BaseModel):
    """Схема для ошибок API"""

    detail: str
    error_code: Optional[str] = None


class SuccessResponse(BaseModel):
    """Схема для успешных ответов"""

    message: str
    data: Optional[dict] = None
