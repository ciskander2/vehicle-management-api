import pytest
from decimal import Decimal
from pydantic import ValidationError
from models import Vehicle


@pytest.fixture
def valid_vehicle():
    return {
        "vin": "1HGCM82633A004352",
        "manufacturer_name": "Honda",
        "description": "Four-door sedan",
        "horsepower": 192,
        "model_name": "Accord",
        "model_year": 2023,
        "purchase_price": "28500.00",
        "fuel_type": "Gasoline"
    }


def test_valid_vehicle(valid_vehicle):
    vehicle = Vehicle(**valid_vehicle)

    assert vehicle.vin == valid_vehicle["vin"]
    assert vehicle.horsepower == 192
    assert vehicle.purchase_price == Decimal("28500.00")


@pytest.mark.parametrize("field,value", [
    ("horsepower", -100),
    ("horsepower", "invalid"),
    ("horsepower", 192.5),
    ("purchase_price", "-500"),
    ("purchase_price", "100.123"),
    ("purchase_price", "10000000000.00"),
    ("model_year", 1800),
    ("model_year", 3000),
    ("vin", ""),
    ("manufacturer_name", ""),
    ("manufacturer_name", "   "),
    ("model_name", ""),
    ("description", ""),
    ("fuel_type", "")
])
def test_invalid_attributes(valid_vehicle, field, value):
    valid_vehicle[field] = value

    with pytest.raises(ValidationError):
        Vehicle(**valid_vehicle)


@pytest.mark.parametrize("field", [
    "vin",
    "manufacturer_name",
    "description",
    "horsepower",
    "model_name",
    "model_year",
    "purchase_price",
    "fuel_type"
])
def test_null_attributes(valid_vehicle, field):
    valid_vehicle[field] = None

    with pytest.raises(ValidationError):
        Vehicle(**valid_vehicle)


@pytest.mark.parametrize("field", [
    "vin",
    "manufacturer_name",
    "description",
    "horsepower",
    "model_name",
    "model_year",
    "purchase_price",
    "fuel_type"
])
def test_missing_attributes(valid_vehicle, field):
    del valid_vehicle[field]

    with pytest.raises(ValidationError):
        Vehicle(**valid_vehicle)


def test_unexpected_attribute(valid_vehicle):
    valid_vehicle["unknown_field"] = "unexpected"

    with pytest.raises(ValidationError):
        Vehicle(**valid_vehicle)


def test_whitespace_stripping(valid_vehicle):
    valid_vehicle["manufacturer_name"] = "  Honda  "

    vehicle = Vehicle(**valid_vehicle)

    assert vehicle.manufacturer_name == "Honda"