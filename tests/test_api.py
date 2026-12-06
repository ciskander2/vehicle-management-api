
import pytest
from uuid import uuid4
from decimal import Decimal
from fastapi.testclient import TestClient

from main import app
import repository


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def vehicle_data():
    data = {
        "vin": uuid4().hex[:17].upper(),
        "manufacturer_name": "Honda",
        "description": "Test vehicle",
        "horsepower": 192,
        "model_name": "Accord",
        "model_year": 2023,
        "purchase_price": "28500.00",
        "fuel_type": "Gasoline"
    }

    yield data

    # Remove the test record even if a test fails.
    repository.delete_vehicle(data["vin"])


@pytest.fixture
def created_vehicle(client, vehicle_data):
    response = client.post("/vehicle", json=vehicle_data)

    assert response.status_code == 201

    return vehicle_data


def test_create_vehicle(client, vehicle_data):
    response = client.post("/vehicle", json=vehicle_data)

    assert response.status_code == 201
    assert response.json()["vin"] == vehicle_data["vin"]
    assert Decimal(response.json()["purchase_price"]) == Decimal("28500.00")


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


def test_duplicate_vin(client, created_vehicle):
    response = client.post("/vehicle", json=created_vehicle)

    assert response.status_code == 422
    assert "detail" in response.json()


def test_case_insensitive_duplicate(client, created_vehicle):
    duplicate = created_vehicle.copy()
    duplicate["vin"] = duplicate["vin"].lower()

    response = client.post("/vehicle", json=duplicate)

    assert response.status_code == 422
    assert "detail" in response.json()


def test_update_vehicle(client, created_vehicle):
    vin = created_vehicle["vin"]
    updated = created_vehicle.copy()
    updated["purchase_price"] = "26000.00"

    response = client.put(f"/vehicle/{vin}", json=updated)

    assert response.status_code == 200
    assert Decimal(response.json()["purchase_price"]) == Decimal("26000.00")

    # Verify that the update persisted.
    retrieved = client.get(f"/vehicle/{vin}")

    assert retrieved.status_code == 200
    assert Decimal(retrieved.json()["purchase_price"]) == Decimal("26000.00")


def test_delete_vehicle(client, created_vehicle):
    vin = created_vehicle["vin"]

    response = client.delete(f"/vehicle/{vin}")

    assert response.status_code == 204
    assert response.content == b""

    retrieved = client.get(f"/vehicle/{vin}")

    assert retrieved.status_code == 404


def test_get_nonexistent_vehicle(client, vehicle_data):
    response = client.get(f"/vehicle/{vehicle_data['vin']}")

    assert response.status_code == 404
    assert "detail" in response.json()


def test_update_nonexistent_vehicle(client, vehicle_data):
    response = client.put(
        f"/vehicle/{vehicle_data['vin']}",
        json=vehicle_data
    )

    assert response.status_code == 404


def test_delete_nonexistent_vehicle(client, vehicle_data):
    response = client.delete(f"/vehicle/{vehicle_data['vin']}")

    assert response.status_code == 404


def test_vin_mismatch(client, created_vehicle):
    updated = created_vehicle.copy()
    updated["vin"] = uuid4().hex[:17].upper()

    response = client.put(
        f"/vehicle/{created_vehicle['vin']}",
        json=updated
    )

    assert response.status_code == 422


def test_malformed_json(client):
    response = client.post(
        "/vehicle",
        content='{"vin":',
        headers={"Content-Type": "application/json"}
    )

    assert response.status_code == 400
    assert "detail" in response.json()


def test_malformed_put_json(client, created_vehicle):
    response = client.put(
        f"/vehicle/{created_vehicle['vin']}",
        content='{"vin":',
        headers={"Content-Type": "application/json"}
    )

    assert response.status_code == 400
    assert "detail" in response.json()


@pytest.mark.parametrize("field,value", [
    ("horsepower", -100),
    ("purchase_price", "-500"),
    ("manufacturer_name", ""),
    ("model_year", 1800),
    ("fuel_type", None),
    ("horsepower", "invalid")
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


def test_invalid_update(client, created_vehicle):
    updated = created_vehicle.copy()
    updated["horsepower"] = -100

    response = client.put(
        f"/vehicle/{created_vehicle['vin']}",
        json=updated
    )

    assert response.status_code == 422

    # Verify that the rejected update did not modify the record.
    retrieved = client.get(f"/vehicle/{created_vehicle['vin']}")

    assert retrieved.status_code == 200
    assert retrieved.json()["horsepower"] == created_vehicle["horsepower"]

# Regression tests


@pytest.fixture
def generated_vehicles(client, vehicle_data):
    payload = vehicle_data.copy()
    del payload["vin"]
    generated_vins = []

    def create():
        response = client.post("/vehicle", json=payload)

        if response.status_code == 201:
            vin = response.json().get("vin")
            if vin:
                generated_vins.append(vin)

        return response

    yield create

    for vin in generated_vins:
        repository.delete_vehicle(vin)


def test_create_without_vin(generated_vehicles):
    response = generated_vehicles()

    assert response.status_code == 201
    assert isinstance(response.json()["vin"], str)
    assert len(response.json()["vin"]) > 0


def test_generated_vins_are_unique(generated_vehicles):
    first = generated_vehicles()
    second = generated_vehicles()

    assert first.status_code == 201
    assert second.status_code == 201

    assert first.json()["vin"].lower() != second.json()["vin"].lower()


def test_get_generated_vehicle(client, generated_vehicles):
    created = generated_vehicles()

    assert created.status_code == 201

    vin = created.json()["vin"]
    response = client.get(f"/vehicle/{vin}")

    assert response.status_code == 200
    assert response.json()["vin"] == vin


def test_update_generated_vehicle(client, generated_vehicles):
    created = generated_vehicles()

    assert created.status_code == 201

    vehicle = created.json()
    vin = vehicle["vin"]
    vehicle["purchase_price"] = "25000.00"

    response = client.put(f"/vehicle/{vin}", json=vehicle)

    assert response.status_code == 200
    assert response.json()["vin"] == vin
    assert Decimal(response.json()["purchase_price"]) == Decimal("25000.00")

    retrieved = client.get(f"/vehicle/{vin}")

    assert retrieved.status_code == 200
    assert Decimal(retrieved.json()["purchase_price"]) == Decimal("25000.00")


def test_delete_generated_vehicle(client, generated_vehicles):
    created = generated_vehicles()

    assert created.status_code == 201

    vin = created.json()["vin"]
    response = client.delete(f"/vehicle/{vin}")

    assert response.status_code == 204
    assert response.content == b""
    assert client.get(f"/vehicle/{vin}").status_code == 404


def test_plain_text_post(client):
    response = client.post(
        "/vehicle",
        content="This is not JSON",
        headers={"Content-Type": "text/plain"}
    )

    assert response.status_code == 400
    assert "detail" in response.json()


def test_plain_text_put(client, created_vehicle):
    response = client.put(
        f"/vehicle/{created_vehicle['vin']}",
        content="This is not JSON",
        headers={"Content-Type": "text/plain"}
    )

    assert response.status_code == 400
    assert "detail" in response.json()


def test_horsepower_integer_overflow(client, vehicle_data):
    vehicle_data["horsepower"] = 2147483648

    response = client.post("/vehicle", json=vehicle_data)

    assert response.status_code == 422
    assert "detail" in response.json()


def test_horsepower_integer_overflow_update(client, created_vehicle):
    updated = created_vehicle.copy()
    updated["horsepower"] = 2147483648

    response = client.put(
        f"/vehicle/{created_vehicle['vin']}",
        json=updated
    )

    assert response.status_code == 422

    retrieved = client.get(f"/vehicle/{created_vehicle['vin']}")

    assert retrieved.status_code == 200
    assert retrieved.json()["horsepower"] == created_vehicle["horsepower"]

