<div align="center">

# 🚘 Vehicle Management API

**A RESTful vehicle inventory service built with FastAPI and PostgreSQL.**

![Python](https://img.shields.io/badge/Python-3.13-3776AB?style=flat-square&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-REST_API-009688?style=flat-square&logo=fastapi&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-Database-4169E1?style=flat-square&logo=postgresql&logoColor=white)
![Supabase](https://img.shields.io/badge/Supabase-Hosting-3FCF8E?style=flat-square&logo=supabase&logoColor=white)
![Tests](https://img.shields.io/badge/Tests-64_passed_locally-2EA44F?style=flat-square)

[Overview](#overview) · [Quick Start](#quick-start) · [API Reference](#api-reference) · [Testing](#testing) · [Design Decisions](#design-decisions)

</div>

---

## Overview

A lightweight backend for creating, retrieving, updating, and deleting vehicle records. The service combines a typed HTTP API with persistent relational storage, database-enforced identifier uniqueness, and automated testing.

| Capability | Implementation |
| --- | --- |
| 🔄 Vehicle management | Five CRUD endpoints |
| 🗄️ Persistence | PostgreSQL, hosted on Supabase during development |
| 🔒 Data integrity | Case-insensitive VIN uniqueness and parameterized SQL |
| 💵 Monetary precision | Python `Decimal` and PostgreSQL `NUMERIC` |
| 🛡️ Input validation | Pydantic with structured JSON errors |
| 🧪 Automated testing | 33 unit tests and 31 component tests |
| 📖 API documentation | Interactive Swagger UI and OpenAPI specification |

## Architecture

```mermaid
flowchart TD
    A[Client / Swagger UI] --> B[FastAPI · main.py]
    B --> C[Pydantic · models.py]
    B --> D[Repository · repository.py]
    D --> E[Connection management · database.py]
    E --> F[(PostgreSQL)]
```

HTTP handling, validation, SQL operations, and connection management are separated to make the service easier to maintain and test.

<details>
<summary><strong>📁 Project structure</strong></summary>

```text
vehicle-management-api/
├── main.py               # HTTP routes and error handling
├── models.py             # Vehicle models and validation
├── repository.py         # Database CRUD operations
├── database.py           # Connection management
├── schema.sql            # Database initialization
├── requirements.txt      # Pinned dependencies
├── .env.example          # Environment configuration template
├── .gitignore
├── README.md
└── tests/
    ├── test_models.py    # Unit tests
    └── test_api.py       # Component tests
```

</details>

## Quick Start

**Prerequisites:** Python 3.13, Git, pip, and access to a PostgreSQL database. A local PostgreSQL instance or hosted service such as Supabase can be used.

### 1. Clone and install

**Unix / macOS**

```bash
git clone https://github.com/ciskander2/vehicle-management-api.git
cd vehicle-management-api
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
```

<details>
<summary><strong>Windows Command Prompt instructions</strong></summary>

```cmd
git clone https://github.com/ciskander2/vehicle-management-api.git
cd vehicle-management-api
py -3.13 -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
copy .env.example .env
```

</details>

### 2. Configure PostgreSQL

Create a database and edit `.env` with its connection string:

```dotenv
DATABASE_URL=postgresql://username:password@localhost:5432/database_name
```

Initialize the schema using either option:

- **Local PostgreSQL:** run the command below with `psql` installed, replacing the example connection string with your database credentials.
- **Supabase:** execute [`schema.sql`](schema.sql) in the SQL Editor and use your PostgreSQL connection string in `.env`. The session pooler is an option for IPv4-only networks.

```bash
psql 'postgresql://username:password@localhost:5432/database_name' -v ON_ERROR_STOP=1 -f schema.sql
```

URL-encode special characters in connection-string passwords. Never commit `.env` or real credentials.

### 3. Launch the API

```bash
python -m uvicorn main:app --port 8001
```

| Resource | Local URL |
| --- | --- |
| API | http://localhost:8001/vehicle |
| Interactive Swagger UI | http://localhost:8001/docs |
| OpenAPI specification | http://localhost:8001/openapi.json |

For development, add `--reload` to the Uvicorn command.

## API Reference

| Method | Endpoint | Description | Success |
| --- | --- | --- | --- |
| `GET` | `/vehicle` | Retrieve all vehicles | `200 OK` |
| `POST` | `/vehicle` | Create a vehicle | `201 Created` |
| `GET` | `/vehicle/{vin}` | Retrieve a vehicle | `200 OK` |
| `PUT` | `/vehicle/{vin}` | Replace vehicle attributes | `200 OK` |
| `DELETE` | `/vehicle/{vin}` | Delete a vehicle | `204 No Content` |

On POST, omitting `vin` generates a 32-character uppercase UUID-based identifier, returned in the created record. A nonempty client-supplied VIN is also accepted. VIN lookups are case-insensitive. An empty collection returns `[]`; successful deletion returns no response body.

### Example request

Save the following as `vehicle.json` if you want to try the command-line examples:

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

To test server-assigned identifiers, omit the `vin` property from the example JSON and POST it. Use the returned VIN in subsequent URLs and include it in the PUT body. The workflow below uses a supplied VIN for reproducibility.

### Try the complete CRUD workflow

```bash
# Create
curl -i -X POST http://localhost:8001/vehicle \
  -H 'Content-Type: application/json' -d @vehicle.json

# List all vehicles
curl -i http://localhost:8001/vehicle

# Retrieve a vehicle (case-insensitive VIN)
curl -i http://localhost:8001/vehicle/1hgcm82633a004352

# Update: edit vehicle.json first, keeping the same VIN
curl -i -X PUT http://localhost:8001/vehicle/1HGCM82633A004352 \
  -H 'Content-Type: application/json' -d @vehicle.json

# Delete
curl -i -X DELETE http://localhost:8001/vehicle/1HGCM82633A004352
```

Alternatively, execute all five operations from Swagger UI.

## Data Model

| Attribute | PostgreSQL type | Validation |
| --- | --- | --- |
| `vin` | `TEXT` | Optional on POST (generated if omitted); required on PUT; nonempty and unique ignoring case |
| `manufacturer_name` | `TEXT` | Required, nonempty |
| `description` | `TEXT` | Required, nonempty |
| `horsepower` | `INTEGER` | Integer from 0 to 2,147,483,647 |
| `model_name` | `TEXT` | Required, nonempty |
| `model_year` | `INTEGER` | 1886 through the following calendar year |
| `purchase_price` | `NUMERIC(12,2)` | Nonnegative, up to 12 digits and 2 decimal places |
| `fuel_type` | `TEXT` | Required, nonempty |

All attributes except VIN on POST are required; explicit null values are rejected. Surrounding whitespace is stripped from strings, and unexpected fields are rejected. Purchase prices are serialized as JSON strings to preserve decimal precision.

## Error Handling

| Status | Scenario |
| --- | --- |
| `400 Bad Request` | Unparseable request body, including malformed JSON and non-JSON plain text |
| `404 Not Found` | Requested vehicle does not exist |
| `422 Unprocessable Entity` | Invalid attributes, duplicate VIN, or URL/body VIN mismatch |

Example validation error (`422`):

```json
{
  "detail": [
    {
      "location": ["body", "horsepower"],
      "message": "Input should be greater than or equal to 0",
      "type": "greater_than_equal"
    }
  ]
}
```

Malformed JSON produces a similar structured error with type `json_invalid` and status `400`. Unparseable plain-text request bodies also return `400`, with validation error types depending on the input. Other HTTP errors use a string in the `detail` field.

## Testing

| Suite | Tests | Scope |
| --- | ---: | --- |
| Unit | 33 | Vehicle models and validation |
| Component | 31 | HTTP endpoints and PostgreSQL persistence |
| **Total** | **64** | **All passed during development** |

```bash
# Run everything
python -m pytest -v

# Unit tests only (no database required)
python -m pytest tests/test_models.py -v

# Component tests only
python -m pytest tests/test_api.py -v
```

Component tests use FastAPI's TestClient, so a separately running Uvicorn server is unnecessary. They require an initialized PostgreSQL database and valid `DATABASE_URL`. Tests generate randomized VINs and clean up their own records. Use a dedicated test database, not production data.

Coverage includes successful CRUD operations, case-insensitive lookup and duplicate rejection, invalid payloads, malformed JSON, missing records, VIN mismatches, server-generated identifiers and their uniqueness, CRUD with generated identifiers, unparseable plain-text requests, integer overflow rejection, and preservation of records after rejected updates.

**Verification:** all 64 tests passed on Windows with Python 3.13.5 (two dependency deprecation warnings). The updated version has not yet been independently verified on Unix.

## Design Decisions

| Decision | Rationale |
| --- | --- |
| FastAPI + Pydantic | Typed request models, validation, and generated API documentation |
| PostgreSQL | Durable storage, transactional guarantees, and relational constraints |
| Repository pattern | Keeps HTTP handling separate from persistence logic |
| Unique index on `LOWER(vin)` | Enforces case-insensitive uniqueness even during concurrent inserts |
| Parameterized SQL | Separates user-supplied values from executable SQL |
| Connection context managers | Commit on success, roll back on failure, and close connections |
| `Decimal` + `NUMERIC(12,2)` | Avoids binary floating-point errors for monetary values |
| Environment-based configuration | Keeps database credentials outside source control |

### Assumptions and scope

- VIN is the primary key. On POST, `VehicleCreate` generates a UUID-based identifier if VIN is omitted; client-supplied VINs are also supported. Generated identifiers are synthetic application identifiers, not manufacturer-issued VINs. PostgreSQL enforces case-insensitive uniqueness.
- VIN is immutable; a PUT request replaces the other attributes and requires a matching VIN in its body.
- VIN validation checks for a nonempty string rather than enforcing the full international VIN format.
- Supabase provides managed PostgreSQL hosting but the application does not depend on Supabase-specific APIs.
- The service is intended for local evaluation; authentication and authorization are not implemented.

### Future improvements

Connection pooling, pagination, authentication, consistent error schemas, database migrations and additional database constraints, isolated test infrastructure, CI, containerization, and operational monitoring.

---

<div align="center">

Built with Python, FastAPI & PostgreSQL.

</div>
