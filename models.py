import re
from datetime import date
from decimal import Decimal
from uuid import uuid4

from pydantic import BaseModel, ConfigDict, Field, field_validator

# A VIN is 1-17 ASCII letters/digits. Real VINs are exactly 17 characters
# (and never contain I, O or Q); the format is deliberately lenient so that
# short test identifiers work. Tighten this one pattern to be stricter.
VIN_PATTERN = r"^[A-Za-z0-9]{1,17}$"
VIN_MAX_LENGTH = 17
_VIN_RE = re.compile(r"[A-Za-z0-9]{1,17}")

MIN_MODEL_YEAR = 1886  # first production automobile


def is_valid_vin(value: str) -> bool:
    """Strict check (re.fullmatch avoids `$` matching before a newline)."""
    return _VIN_RE.fullmatch(value) is not None


def generate_vin() -> str:
    return uuid4().hex[:VIN_MAX_LENGTH].upper()


class VehicleAttributes(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    manufacturer_name: str = Field(min_length=1)
    description: str = Field(min_length=1)
    horsepower: int = Field(ge=0, le=2147483647, strict=True)
    model_name: str = Field(min_length=1)
    model_year: int = Field(ge=MIN_MODEL_YEAR, strict=True)
    purchase_price: Decimal = Field(ge=0, max_digits=12, decimal_places=2)
    fuel_type: str = Field(min_length=1)

    @field_validator("model_year")
    @classmethod
    def model_year_not_too_far_ahead(cls, value: int) -> int:
        # Evaluated per request, not at import time.
        latest = date.today().year + 1
        if value > latest:
            raise ValueError(f"Input should be less than or equal to {latest}")
        return value

    @field_validator(
        "manufacturer_name", "description", "model_name", "fuel_type"
    )
    @classmethod
    def reject_invalid_text(cls, value: str) -> str:
        if "\x00" in value:
            raise ValueError("Text fields cannot contain null characters")
        try:
            value.encode("utf-8")
        except UnicodeEncodeError:
            raise ValueError("Text fields must contain valid UTF-8 characters")
        return value


class VehicleCreate(VehicleAttributes):
    """POST body. `vin` is optional: if omitted the server generates one.

    An explicit `"vin": null` is rejected (422) like any other null attribute.
    """

    vin: str = Field(
        default_factory=generate_vin,
        min_length=1,
        max_length=VIN_MAX_LENGTH,
        pattern=VIN_PATTERN,
    )


class Vehicle(VehicleAttributes):
    """Complete record: PUT body and every response."""

    vin: str = Field(
        min_length=1, max_length=VIN_MAX_LENGTH, pattern=VIN_PATTERN
    )
