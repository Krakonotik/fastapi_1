from datetime import datetime
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, Field, ConfigDict


class AdvertisementBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=200, description="Заголовок")
    description: str = Field(..., min_length=1, description="Описание")
    price: Decimal = Field(..., ge=0, description="Цена")
    author: str = Field(..., min_length=1, max_length=100, description="Автор")


class AdvertisementCreate(AdvertisementBase):
    pass


class AdvertisementUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = Field(None, min_length=1)
    price: Optional[Decimal] = Field(None, ge=0)
    author: Optional[str] = Field(None, min_length=1, max_length=100)


class AdvertisementResponse(AdvertisementBase):
    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
