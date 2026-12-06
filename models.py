from uuid import uuid4
from datetime import date
from decimal import Decimal
from pydantic import BaseModel, Field, ConfigDict


class Vehicle(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid"
    )

    vin: str = Field(min_length=1)
    manufacturer_name: str = Field(min_length=1)
    description: str = Field(min_length=1)
    horsepower: int = Field(
        ge=0,
        le=2147483647,
        strict=True
    )
    model_name: str = Field(min_length=1)
    model_year: int = Field(
        ge=1886,
        le=date.today().year + 1,
        strict=True
    )
    purchase_price: Decimal = Field(
        ge=0,
        max_digits=12,
        decimal_places=2
    )
    fuel_type: str = Field(min_length=1)


class VehicleCreate(Vehicle):
    vin: str = Field(
        default_factory=lambda: uuid4().hex.upper(),
        min_length=1
    )