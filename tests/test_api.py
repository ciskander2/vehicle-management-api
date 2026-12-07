
import pytest
from uuid import uuid4
from decimal import Decimal
from fastapi.testclient import TestClient

from main import app
from models import Vehicle
import main
import repository


@pytest.fixture
def client(database_schema):
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def vehicle_data():
    return {
        "manufacturer_name": "Honda",
        "description": "Test vehicle",
        "horsepower": 192,
        "model_name": "Accord",
        "model_year": 2023,
        "purchase_price": "28500.00",
        "fuel_type": "Gasoline"
    }


@pytest.fixture
def create_test_vehicle(client, vehicle_data):
    generated_vins = []

    def create(payload=None):
        data = vehicle_data.copy() if payload is None else payload

        response = client.post("/vehicle", json=data)

        if response.status_code == 201:
            vin = response.json()["vin"]
            generated_vins.append(vin)

        return response

    yield create

    for vin in generated_vins:
        repository.delete_vehicle(vin)


@pytest.fixture
def created_vehicle(create_test_vehicle):
    response = create_test_vehicle()

    assert response.status_code == 201

    return response.json()


# CRUD operations


def test_create_vehicle(create_test_vehicle):
    response = create_test_vehicle()

    assert response.status_code == 201

    vehicle = response.json()

    assert len(vehicle["vin"]) == 17
    assert vehicle["vin"].isascii()
    assert vehicle["vin"].isalnum()
    assert vehicle["manufacturer_name"] == "Honda"
    assert Decimal(vehicle["purchase_price"]) == Decimal("28500.00")


def test_get_all_vehicles(client, created_vehicle):
    response = client.get("/vehicle")

    assert response.status_code == 200
    assert isinstance(response.json(), list)

    assert any(
        vehicle["vin"] == created_vehicle["vin"]
        for vehicle in response.json()
    )


def test_get_vehicle(client, created_vehicle):
    vin = created_vehicle["vin"]

    response = client.get(f"/vehicle/{vin}")

    assert response.status_code == 200
    assert response.json()["vin"] == vin


def test_case_insensitive_lookup(client, created_vehicle):
    vin = created_vehicle["vin"].lower()

    response = client.get(f"/vehicle/{vin}")

    assert response.status_code == 200
    assert response.json()["vin"] == created_vehicle["vin"]


def test_update_vehicle(client, created_vehicle):
    vin = created_vehicle["vin"]

    updated = created_vehicle.copy()
    updated["purchase_price"] = "26000.00"

    response = client.put(f"/vehicle/{vin}", json=updated)

    assert response.status_code == 200
    assert response.json()["vin"] == vin
    assert Decimal(response.json()["purchase_price"]) == Decimal("26000.00")

    retrieved = client.get(f"/vehicle/{vin}")

    assert retrieved.status_code == 200
    assert Decimal(retrieved.json()["purchase_price"]) == Decimal("26000.00")


def test_case_insensitive_update(client, created_vehicle):
    vin = created_vehicle["vin"]

    updated = created_vehicle.copy()
    updated["description"] = "Updated vehicle"

    response = client.put(
        f"/vehicle/{vin.lower()}",
        json=updated
    )

    assert response.status_code == 200
    assert response.json()["vin"] == vin
    assert response.json()["description"] == "Updated vehicle"


def test_delete_vehicle(client, created_vehicle):
    vin = created_vehicle["vin"]

    response = client.delete(f"/vehicle/{vin}")

    assert response.status_code == 204
    assert response.content == b""

    retrieved = client.get(f"/vehicle/{vin}")

    assert retrieved.status_code == 404


def test_case_insensitive_delete(client, created_vehicle):
    vin = created_vehicle["vin"]

    response = client.delete(f"/vehicle/{vin.lower()}")

    assert response.status_code == 204
    assert client.get(f"/vehicle/{vin}").status_code == 404


# Missing records


def test_get_nonexistent_vehicle(client):
    vin = uuid4().hex[:17].upper()

    response = client.get(f"/vehicle/{vin}")

    assert response.status_code == 404
    assert "detail" in response.json()


def test_update_nonexistent_vehicle(client, vehicle_data):
    vin = uuid4().hex[:17].upper()

    data = {
        "vin": vin,
        **vehicle_data
    }

    response = client.put(
        f"/vehicle/{vin}",
        json=data
    )

    assert response.status_code == 404


def test_delete_nonexistent_vehicle(client):
    vin = uuid4().hex[:17].upper()

    response = client.delete(f"/vehicle/{vin}")

    assert response.status_code == 404


def test_vin_mismatch(client, created_vehicle):
    updated = created_vehicle.copy()
    updated["vin"] = uuid4().hex[:17].upper()

    response = client.put(
        f"/vehicle/{created_vehicle['vin']}",
        json=updated
    )

    assert response.status_code == 422


# Server-generated identifiers


def test_generated_vins_are_unique(create_test_vehicle):
    first = create_test_vehicle()
    second = create_test_vehicle()

    assert first.status_code == 201
    assert second.status_code == 201

    assert first.json()["vin"].lower() != second.json()["vin"].lower()


def test_client_supplied_vin_is_used(create_test_vehicle, vehicle_data):
    vehicle_data["vin"] = "1HGCM82633A004352"

    response = create_test_vehicle(vehicle_data)

    assert response.status_code == 201
    assert response.json()["vin"] == "1HGCM82633A004352"


def test_short_client_supplied_vin_is_used(create_test_vehicle, vehicle_data):
    vehicle_data["vin"] = "ABC123"

    response = create_test_vehicle(vehicle_data)

    assert response.status_code == 201
    assert response.json()["vin"] == "ABC123"


@pytest.mark.parametrize("vin", ["1HGCM82633A004352", "1hgcm82633a004352"])
def test_duplicate_client_vin_conflicts_case_insensitively(
    client, create_test_vehicle, vehicle_data, vin
):
    first = dict(vehicle_data, vin="1HGCM82633A004352")
    assert create_test_vehicle(first).status_code == 201

    duplicate = dict(vehicle_data, vin=vin, description="Duplicate")
    response = client.post("/vehicle", json=duplicate)

    assert response.status_code == 409
    assert response.json()["detail"][0]["type"] == "duplicate_vin"

    # The original record is untouched.
    original = client.get("/vehicle/1HGCM82633A004352").json()
    assert original["description"] == vehicle_data["description"]


@pytest.mark.parametrize("vin", [
    "A/B",
    "..",
    "İ",
    "A" * 18,
    "A" * 3000,
    "A B",
    "",
    "AB\nC",
    None,
    12345,
])
def test_invalid_client_supplied_vin_rejected(client, vehicle_data, vin):
    vehicle_data["vin"] = vin

    response = client.post("/vehicle", json=vehicle_data)

    assert response.status_code == 422
    assert "detail" in response.json()


def test_identifier_collision_retry(
    created_vehicle,
    create_test_vehicle,
    monkeypatch
):
    existing_vin = created_vehicle["vin"]
    new_vin = uuid4().hex[:17].upper()

    identifiers = iter([existing_vin, new_vin])

    monkeypatch.setattr(
        main,
        "generate_vin",
        lambda: next(identifiers)
    )

    response = create_test_vehicle()

    assert response.status_code == 201
    assert response.json()["vin"] == new_vin


def test_case_insensitive_collision_retry(
    created_vehicle,
    create_test_vehicle,
    monkeypatch
):
    existing_vin = created_vehicle["vin"]
    new_vin = uuid4().hex[:17].upper()

    identifiers = iter([existing_vin.lower(), new_vin])

    monkeypatch.setattr(
        main,
        "generate_vin",
        lambda: next(identifiers)
    )

    response = create_test_vehicle()

    assert response.status_code == 201
    assert response.json()["vin"] == new_vin


def test_identifier_collision_limit(
    client,
    created_vehicle,
    vehicle_data,
    monkeypatch
):
    existing_vin = created_vehicle["vin"]
    attempts = []

    def duplicate_vin():
        attempts.append(existing_vin)
        return existing_vin

    monkeypatch.setattr(
        main,
        "generate_vin",
        duplicate_vin
    )

    response = client.post("/vehicle", json=vehicle_data)

    assert response.status_code == 503
    assert "detail" in response.json()
    assert len(attempts) == 5

    assert client.get(f"/vehicle/{existing_vin}").status_code == 200


# Malformed requests


@pytest.mark.parametrize("body,content_type", [
    ('{"manufacturer_name":', "application/json"),
    ("This is not JSON", "text/plain"),
    ("", "application/json"),
    ("[]", "application/json"),
    ('"text"', "application/json"),
    ("123", "application/json"),
    ("null", "application/json"),
    ("true", "application/json")
])
def test_malformed_post(client, body, content_type):
    response = client.post(
        "/vehicle",
        content=body,
        headers={"Content-Type": content_type}
    )

    assert response.status_code == 400
    assert "detail" in response.json()


@pytest.mark.parametrize("body,content_type", [
    ('{"manufacturer_name":', "application/json"),
    ("This is not JSON", "text/plain"),
    ("", "application/json"),
    ("[]", "application/json"),
    ('"text"', "application/json"),
    ("123", "application/json"),
    ("null", "application/json"),
    ("true", "application/json")
])
def test_malformed_put(client, created_vehicle, body, content_type):
    response = client.put(
        f"/vehicle/{created_vehicle['vin']}",
        content=body,
        headers={"Content-Type": content_type}
    )

    assert response.status_code == 400
    assert "detail" in response.json()


def test_empty_object(client):
    response = client.post("/vehicle", json={})

    assert response.status_code == 422
    assert "detail" in response.json()


# Invalid vehicle attributes


@pytest.mark.parametrize("field,value", [
    ("horsepower", -100),
    ("horsepower", 2147483648),
    ("horsepower", "invalid"),
    ("purchase_price", "-500"),
    ("purchase_price", "100.123"),
    ("manufacturer_name", ""),
    ("model_year", 1800),
    ("fuel_type", None)
])
def test_invalid_attributes(client, vehicle_data, field, value):
    vehicle_data[field] = value

    response = client.post("/vehicle", json=vehicle_data)

    assert response.status_code == 422
    assert "detail" in response.json()


def test_missing_attribute(client, vehicle_data):
    del vehicle_data["manufacturer_name"]

    response = client.post("/vehicle", json=vehicle_data)

    assert response.status_code == 422


@pytest.mark.parametrize("value", [
    -100,
    2147483648
])
def test_invalid_update(client, created_vehicle, value):
    updated = created_vehicle.copy()
    updated["horsepower"] = value

    response = client.put(
        f"/vehicle/{created_vehicle['vin']}",
        json=updated
    )

    assert response.status_code == 422

    retrieved = client.get(f"/vehicle/{created_vehicle['vin']}")

    assert retrieved.status_code == 200
    assert retrieved.json()["horsepower"] == created_vehicle["horsepower"]


# NUL character regression tests


@pytest.mark.parametrize("field", [
    "manufacturer_name",
    "description",
    "model_name",
    "fuel_type"
])
def test_null_character_post(
    client,
    vehicle_data,
    field,
    monkeypatch
):
    vehicle_data[field] = "Invalid\x00text"

    def unexpected_insert(*args, **kwargs):
        pytest.fail("Invalid data reached the repository")

    monkeypatch.setattr(
        repository,
        "create_vehicle",
        unexpected_insert
    )

    response = client.post("/vehicle", json=vehicle_data)

    assert response.status_code == 422
    assert "detail" in response.json()


@pytest.mark.parametrize("field", [
    "manufacturer_name",
    "description",
    "model_name",
    "fuel_type"
])
def test_null_character_put(
    client,
    created_vehicle,
    field,
    monkeypatch
):
    updated = created_vehicle.copy()
    updated[field] = "Invalid\x00text"

    def unexpected_update(*args, **kwargs):
        pytest.fail("Invalid data reached the repository")

    monkeypatch.setattr(
        repository,
        "update_vehicle",
        unexpected_update
    )

    response = client.put(
        f"/vehicle/{created_vehicle['vin']}",
        json=updated
    )

    assert response.status_code == 422
    assert "detail" in response.json()

    retrieved = client.get(f"/vehicle/{created_vehicle['vin']}")

    assert retrieved.status_code == 200
    assert retrieved.json()[field] == created_vehicle[field]


# VIN validation regression tests


@pytest.mark.parametrize("vin", [
    "A/B",
    "..",
    "İ",
    "A" * 3000
])
def test_invalid_vin_on_update(client, created_vehicle, vin):
    updated = created_vehicle.copy()
    updated["vin"] = vin

    response = client.put(
        f"/vehicle/{created_vehicle['vin']}",
        json=updated
    )

    assert response.status_code == 422
    assert "detail" in response.json()


@pytest.mark.parametrize("vin", [
    "A" * 18,
    "A_B",
    "%C4%B0",
    "%00",
])
def test_impossible_vin_in_path_is_not_found(client, vin):
    for method in (client.get, client.delete):
        response = method(f"/vehicle/{vin}")
        assert response.status_code == 404
        assert response.json()["detail"][0]["type"] == "not_found"


def test_error_bodies_share_one_shape(client):
    responses = [
        client.get("/vehicle/DOESNOTEXIST"),          # 404 from a route
        client.get("/no-such-route"),                 # 404 from the framework
        client.post("/vehicle", json={}),             # 422
        client.post("/vehicle", content="{",          # 400
                    headers={"Content-Type": "application/json"}),
    ]

    assert [r.status_code for r in responses] == [404, 404, 422, 400]
    for response in responses:
        for error in response.json()["detail"]:
            assert set(error) == {"location", "message", "type"}


def test_model_year_allows_next_year_only(client, vehicle_data):
    from datetime import date

    vehicle_data["model_year"] = date.today().year + 2
    assert client.post("/vehicle", json=vehicle_data).status_code == 422


def test_valid_unicode_description(create_test_vehicle, vehicle_data):
    vehicle_data["description"] = "Véhicule électrique"

    response = create_test_vehicle(vehicle_data)

    assert response.status_code == 201
    assert response.json()["description"] == "Véhicule électrique"


def test_maximum_horsepower(create_test_vehicle, vehicle_data):
    vehicle_data["horsepower"] = 2147483647

    response = create_test_vehicle(vehicle_data)

    assert response.status_code == 201
    assert response.json()["horsepower"] == 2147483647
