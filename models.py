
from uuid import uuid4
from datetime import date
from decimal import Decimal
from pydantic import BaseModel, Field, ConfigDict, field_validator


VIN_PATTERN = r"^(?:[A-Za-z0-9]{1,17}|[A-Fa-f0-9]{32})$"
VIN_MAX_LENGTH = 32


def generate_vin() -> str:
    return uuid4().hex[:17].upper()


class VehicleAttributes(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid"
    )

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

    @field_validator(
        "manufacturer_name",
        "description",
        "model_name",
        "fuel_type"
    )
    @classmethod
    def reject_null_characters(cls, value: str) -> str:
        if "\x00" in value:
            raise ValueError(
                "Text fields cannot contain null characters"
            )

        try:
            value.encode("utf-8")
        except UnicodeEncodeError:
            raise ValueError(
                "Text fields must contain valid UTF-8 characters"
            )

        return value


class VehicleCreate(VehicleAttributes):
    pass


class Vehicle(VehicleAttributes):
    vin: str = Field(
        min_length=1,
        max_length=VIN_MAX_LENGTH,
        pattern=VIN_PATTERN
    )
