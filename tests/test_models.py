
import pytest
from decimal import Decimal
from pydantic import ValidationError
from models import Vehicle, VehicleCreate, generate_vin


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


@pytest.fixture
def valid_creation_data(valid_vehicle):
    data = valid_vehicle.copy()
    del data["vin"]
    return data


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
    ("fuel_type", ""),
    ("horsepower", 2147483648),
    ("vin", "A/B"),
    ("vin", ".."),
    ("vin", "İ"),
    ("vin", "A B"),
    ("vin", "A" * 3000),
    ("vin", "A" * 18),
    ("vin", "ABC\x00DEF")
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


# Server-generated identifier tests


def test_valid_creation_without_vin(valid_creation_data):
    vehicle = VehicleCreate(**valid_creation_data)

    assert vehicle.manufacturer_name == "Honda"
    assert vehicle.horsepower == 192


def test_creation_accepts_client_vin(valid_vehicle):
    vehicle = VehicleCreate(**valid_vehicle)

    assert vehicle.vin == valid_vehicle["vin"]
    assert "vin" in vehicle.model_fields_set


def test_creation_without_vin_generates_one(valid_creation_data):
    vehicle = VehicleCreate(**valid_creation_data)

    assert len(vehicle.vin) == 17
    assert "vin" not in vehicle.model_fields_set


def test_creation_rejects_null_vin(valid_creation_data):
    valid_creation_data["vin"] = None

    with pytest.raises(ValidationError):
        VehicleCreate(**valid_creation_data)


def test_generated_vin_format():
    vin = generate_vin()

    assert len(vin) == 17
    assert vin.isascii()
    assert vin.isalnum()
    assert vin == vin.upper()


def test_generated_vins_are_distinct():
    identifiers = {
        generate_vin()
        for _ in range(100)
    }

    assert len(identifiers) == 100


def test_generated_vin_builds_valid_vehicle(valid_creation_data):
    vehicle = Vehicle(
        vin=generate_vin(),
        **valid_creation_data
    )

    assert len(vehicle.vin) == 17
    assert vehicle.manufacturer_name == "Honda"


# Text validation regression tests


@pytest.mark.parametrize("field", [
    "manufacturer_name",
    "description",
    "model_name",
    "fuel_type"
])
def test_null_characters_rejected(valid_vehicle, field):
    valid_vehicle[field] = "Invalid\x00text"

    with pytest.raises(ValidationError):
        Vehicle(**valid_vehicle)


@pytest.mark.parametrize("field", [
    "manufacturer_name",
    "description",
    "model_name",
    "fuel_type"
])
def test_creation_rejects_null_characters(
    valid_creation_data,
    field
):
    valid_creation_data[field] = "Invalid\x00text"

    with pytest.raises(ValidationError):
        VehicleCreate(**valid_creation_data)


def test_invalid_unicode_rejected(valid_creation_data):
    valid_creation_data["description"] = "\ud800"

    with pytest.raises(ValidationError):
        VehicleCreate(**valid_creation_data)


def test_valid_unicode_accepted(valid_creation_data):
    valid_creation_data["description"] = "Véhicule électrique"

    vehicle = VehicleCreate(**valid_creation_data)

    assert vehicle.description == "Véhicule électrique"


def test_maximum_horsepower_accepted(valid_vehicle):
    valid_vehicle["horsepower"] = 2147483647

    vehicle = Vehicle(**valid_vehicle)

    assert vehicle.horsepower == 2147483647


def test_maximum_vin_length_accepted(valid_vehicle):
    valid_vehicle["vin"] = "A" * 17

    vehicle = Vehicle(**valid_vehicle)

    assert len(vehicle.vin) == 17


# VIN format tests


@pytest.mark.parametrize("vin", [
    "A",
    "ABC123",
    "1HGCM82633A004352",
    "1hgcm82633a004352",
])
def test_accepted_vin_formats(valid_vehicle, vin):
    valid_vehicle["vin"] = vin

    assert Vehicle(**valid_vehicle).vin == vin
    assert VehicleCreate(**valid_vehicle).vin == vin


@pytest.mark.parametrize("vin", [
    "A" * 18,
    "A" * 32,
    "AB-C",
    "AB\nC",
])
def test_rejected_vin_formats(valid_vehicle, vin):
    valid_vehicle["vin"] = vin

    with pytest.raises(ValidationError):
        Vehicle(**valid_vehicle)
    with pytest.raises(ValidationError):
        VehicleCreate(**valid_vehicle)


def test_model_year_upper_bound_is_next_year(valid_vehicle):
    from datetime import date

    valid_vehicle["model_year"] = date.today().year + 1
    Vehicle(**valid_vehicle)

    valid_vehicle["model_year"] = date.today().year + 2
    with pytest.raises(ValidationError):
        Vehicle(**valid_vehicle)


def test_vin_surrounding_whitespace_is_stripped(valid_vehicle):
    valid_vehicle["vin"] = "  ABC123 \n"

    assert Vehicle(**valid_vehicle).vin == "ABC123"
    assert VehicleCreate(**valid_vehicle).vin == "ABC123"
