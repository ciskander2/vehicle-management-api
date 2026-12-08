# Vehicle Management API

A small CRUD service for vehicle records, built with FastAPI and PostgreSQL.

## Quick start

Requires Python 3.11+ and either Docker or any PostgreSQL instance.

**macOS / Linux**

```bash
git clone https://github.com/ciskander2/vehicle-management-api-3.git
cd vehicle-management-api-3

docker compose up -d                  # PostgreSQL on :5433, schema applied automatically
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env                  # already points at the docker-compose database

python -m uvicorn main:app --port 8001
```

**Windows (Command Prompt)**

```bat
git clone https://github.com/ciskander2/vehicle-management-api-3.git
cd vehicle-management-api-3

docker compose up -d
py -3 -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env

python -m uvicorn main:app --port 8001
```

The database is published on host port **5433**, not 5432, so it never clashes with a PostgreSQL you may already have installed.

- API: <http://localhost:8001/vehicle>
- Swagger UI: <http://localhost:8001/docs>

**Try it** (Unix shell; in Swagger UI you can do the same by clicking):

```bash
curl -i -X POST http://localhost:8001/vehicle -H 'Content-Type: application/json' -d '{
  "manufacturer_name": "Honda", "description": "Four-door sedan", "horsepower": 192,
  "model_name": "Accord", "model_year": 2023, "purchase_price": "28500.00", "fuel_type": "Gasoline"
}'
curl -i http://localhost:8001/vehicle
```

**Without Docker:** create a database, set `DATABASE_URL` in `.env`, and apply the schema with
`psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f schema.sql`.

## Tests

```bash
pytest                       # everything
pytest tests/test_models.py  # unit tests only, no database needed
```

Component tests (`tests/test_api.py`) use FastAPI's `TestClient`, so no server needs to be running.
They need PostgreSQL, create the table themselves if it is missing, and delete the records they create.
To keep them away from your dev data, set `TEST_DATABASE_URL` (in `.env` or the shell) to a separate database.

## API

| Method | URI | Success | Notes |
|---|---|---|---|
| `GET` | `/vehicle` | `200` | All vehicles (`[]` if none), ordered by VIN |
| `POST` | `/vehicle` | `201` | Returns the created vehicle. `vin` is optional (see below) |
| `GET` | `/vehicle/{vin}` | `200` | |
| `PUT` | `/vehicle/{vin}` | `200` | Full replacement; body must include a `vin` matching the URL |
| `DELETE` | `/vehicle/{vin}` | `204` | No body |

VIN lookups are case-insensitive everywhere.

### Vehicle

```json
{
  "vin": "1HGCM82633A004352",
  "manufacturer_name": "Honda",
  "description": "Four-door sedan",
  "horsepower": 192,
  "model_name": "Accord",
  "model_year": 2023,
  "purchase_price": "28500.00",
  "fuel_type": "Gasoline"
}
```

| Field | Rules |
|---|---|
| `vin` | 1–17 ASCII letters/digits; unique ignoring case |
| `manufacturer_name`, `description`, `model_name`, `fuel_type` | Non-empty after trimming; no NUL characters |
| `horsepower` | Integer, 0 – 2,147,483,647 (a JSON string like `"192"` is rejected) |
| `model_year` | Integer, 1886 – next calendar year |
| `purchase_price` | Decimal ≥ 0, at most 12 digits and 2 decimal places. Sent and returned as a JSON **string** to avoid float rounding |

All fields are required except `vin` on `POST`. Nulls and unknown fields are rejected.

### The VIN on `POST`

The spec says the VIN identifies a vehicle *and* that the system assigns the identifier. This service supports both readings:

- **Send a `vin`** and it is used as the identifier. If a vehicle with that VIN already exists (in any letter case) the response is `409 Conflict`.
- **Omit `vin`** and the server generates a 17-character uppercase hex identifier.

An explicit `"vin": null` is a `422`. Generated identifiers are synthetic, not manufacturer-issued VINs.

### Errors

| Status | When |
|---|---|
| `400` | Body can't be parsed as a JSON object (malformed JSON, empty body, plain text, array, number…) |
| `422` | Valid JSON object but invalid: missing/null/malformed attributes, unknown fields, URL/body VIN mismatch |
| `404` | No such vehicle (a VIN that could never be valid, like one with 18 characters, is also 404) |
| `409` | `POST` with a VIN that already exists |
| `503` | Database unreachable, or 5 consecutive generated-VIN collisions |

Every error body has the same shape:

```json
{"detail": [{"location": ["body", "horsepower"], "message": "Input should be a valid integer", "type": "int_type"}]}
```

`location` is empty for errors that aren't about a specific field.

## Design

```
main.py        routes and error handling
models.py      Pydantic models and validation
repository.py  SQL (parameterized) for each operation
database.py    connection management (reads DATABASE_URL)
schema.sql     table + unique index on LOWER(vin)
docker-compose.yml  local PostgreSQL (applies schema.sql on first start)
tests/         test_models.py (unit, no DB) and test_api.py (component, needs PostgreSQL)
```

- **Uniqueness lives in the database**: `vin` is the primary key and a unique index on `LOWER(vin)` makes it case-insensitive even under concurrent inserts.
- **Validation happens before SQL**: invalid input never reaches the repository.
- **400 vs 422**: a custom handler returns 400 when the body isn't a JSON object and 422 when it is but is invalid.
- **Money** is `Decimal` in Python and `NUMERIC(12,2)` in PostgreSQL.
- The VIN format is intentionally lenient (see the comment in `models.py`); real VINs are exactly 17 characters without I, O or Q. Tighten `VIN_PATTERN` for stricter validation.

## Not included

Authentication, pagination, a connection pool (each request opens a connection), schema migrations, CI.
