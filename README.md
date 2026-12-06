<div align="center">

# 🚘 Vehicle Management API

**A RESTful vehicle inventory service built with FastAPI and PostgreSQL.**

![Python](https://img.shields.io/badge/Python-3.13-3776AB?style=flat-square&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-REST_API-009688?style=flat-square&logo=fastapi&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-Database-4169E1?style=flat-square&logo=postgresql&logoColor=white)
![Supabase](https://img.shields.io/badge/Supabase-Hosting-3FCF8E?style=flat-square&logo=supabase&logoColor=white)
![Tests](https://img.shields.io/badge/Tests-142_passed_Windows_and_Linux-2EA44F?style=flat-square)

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
| 🧪 Automated testing | 70 unit tests and 72 component tests |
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

HTTP handling, validation, SQL operations, and connection management are separated to make the service easier to maintain and test. `VehicleAttributes` contains shared validation, `VehicleCreate` defines POST input, and `Vehicle` defines complete records for PUT and responses. Invalid inputs are rejected before SQL execution.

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
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
```

**Troubleshooting (Debian/Ubuntu only):** If creating
the virtual environment fails with an
`ensurepip is not available` error, install the
matching Python venv package:

```bash
sudo apt update
sudo apt install python3.13-venv
```

Then rerun `python3.13 -m venv .venv` and continue
with the existing setup steps. These `apt` commands
apply to Debian/Ubuntu, not macOS.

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

POST accepts the seven vehicle attributes without `vin`. The server assigns a 17-character uppercase hexadecimal identifier and returns it in the created record. Client-supplied VINs on POST are rejected with `422`. Existing VINs remain accessible using their original identifiers, including legacy 32-character hexadecimal VINs. VIN lookups are case-insensitive. An empty collection returns `[]`; successful deletion returns no response body.

### Example request

Save the following as `vehicle.json` if you want to try the command-line examples:

```json
{
  "manufacturer_name": "Honda",
  "description": "Four-door sedan",
  "horsepower": 192,
  "model_name": "Accord",
  "model_year": 2023,
  "purchase_price": "28500.00",
  "fuel_type": "Gasoline"
}
```

The server returns the assigned VIN in its `201 Created` response. Use that identifier in subsequent URLs and include it in the PUT body.

### Try the complete CRUD workflow (Unix shell)

```bash
# Create; save the returned complete vehicle for subsequent requests
curl --fail -sS -X POST http://localhost:8001/vehicle \
  -H 'Content-Type: application/json' -d @vehicle.json -o created.json

# Extract the assigned VIN using Python (no jq dependency)
VIN=$(python -c 'import json; print(json.load(open("created.json"))["vin"])')

# List all vehicles
curl -i http://localhost:8001/vehicle

# Retrieve the created vehicle
curl -i "http://localhost:8001/vehicle/$VIN"

# Update the price while retaining the assigned VIN
python -c 'import json; d=json.load(open("created.json")); d["purchase_price"]="26000.00"; json.dump(d, open("updated.json", "w"))'
curl -i -X PUT "http://localhost:8001/vehicle/$VIN" \
  -H 'Content-Type: application/json' -d @updated.json

# Delete
curl -i -X DELETE "http://localhost:8001/vehicle/$VIN"
```

Alternatively, execute all five operations from Swagger UI.

## Data Model

| Attribute | PostgreSQL type | Validation |
| --- | --- | --- |
| `vin` | `TEXT` | Server-assigned on POST; required on PUT; 1–17 ASCII alphanumeric characters or exactly 32 ASCII hexadecimal characters; unique ignoring case |
| `manufacturer_name` | `TEXT` | Required, nonempty |
| `description` | `TEXT` | Required, nonempty |
| `horsepower` | `INTEGER` | Integer from 0 to 2,147,483,647 |
| `model_name` | `TEXT` | Required, nonempty |
| `model_year` | `INTEGER` | 1886 through the following calendar year |
| `purchase_price` | `NUMERIC(12,2)` | Nonnegative, up to 12 digits and 2 decimal places |
| `fuel_type` | `TEXT` | Required, nonempty |

All seven descriptive attributes are required on POST and PUT; PUT also requires the existing VIN. Explicit null values and unexpected fields are rejected. Surrounding whitespace is stripped from strings. Descriptive text must be valid UTF-8 and cannot contain NUL characters (`\u0000`). VIN path parameters, PUT body VINs and response VINs share the same compatibility rule: 1–17 ASCII alphanumeric characters or exactly 32 ASCII hexadecimal characters. Lengths 18–31, values longer than 32 characters, and 32-character non-hexadecimal identifiers are rejected. Purchase prices are serialized as JSON strings to preserve decimal precision.

## Error Handling

| Status | Scenario |
| --- | --- |
| `400 Bad Request` | Unparseable or empty request body, malformed JSON, non-JSON plain text, or a JSON value that is not an object |
| `404 Not Found` | Requested vehicle does not exist |
| `422 Unprocessable Entity` | Invalid or missing attributes, supplied VIN on POST, invalid VIN path parameter, or URL/body VIN mismatch |
| `503 Service Unavailable` | Five consecutive identifier allocation collisions |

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
| Unit | 70 | Vehicle models, validation and identifier generation |
| Component | 72 | HTTP endpoints, PostgreSQL persistence and selected mocked failure paths |
| **Total** | **142** | **All passed on Windows and Ubuntu Linux** |

```bash
# Run everything
python -m pytest -v

# Unit tests only (no database required)
python -m pytest tests/test_models.py -v

# Component tests only
python -m pytest tests/test_api.py -v
```

Component tests use FastAPI's TestClient, so a separately running Uvicorn server is unnecessary. They require an initialized PostgreSQL database and valid `DATABASE_URL`. Tests obtain server-generated VINs and clean up their own records. The legacy compatibility fixture inserts a 32-character VIN directly through the repository, bypassing POST, and verifies collection retrieval, individual retrieval, case-insensitive update and deletion. Selected tests use pytest monkeypatch to force collisions and verify that invalid input never reaches the repository. Use a dedicated test database, not production data.

Coverage includes all CRUD operations, case-insensitive lookup/update/delete, server-assigned identifiers, collision retries and exhaustion, rejection of client-assigned VINs, unsafe and oversized VINs, malformed and non-object JSON, missing records and attributes, NUL and Unicode validation, integer overflow and boundary values, preservation of records after rejected updates, and backward-compatible CRUD operations on legacy 32-character identifiers.

**Verification:** Python 3.13.5 was used on both platforms with the configured Supabase PostgreSQL database.

| Environment | Result | Runtime |
| --- | --- | --- |
| Windows | 142 passed, 2 dependency deprecation warnings | 68.86 s |
| Ubuntu 22.04 (WSL 2) | 142 passed (reported) | Not recorded |

The Linux environment was installed using uv with Python 3.13.5; uv is not an application dependency. A localhost smoke test of the preceding 125-test version also returned HTTP 200 and an empty JSON array. These results describe the tested development environment, not an independent fresh database installation.

## Design Decisions

| Decision | Rationale |
| --- | --- |
| FastAPI + Pydantic | Typed request models, validation before database operations, and generated API documentation |
| Separate creation and complete vehicle models | POST cannot accept a VIN; PUT and responses include the assigned identifier |
| Server-assigned VIN with bounded retries | Generates a synthetic identifier with up to five total allocation attempts on database uniqueness violations |
| Shared VIN validation | Preserves legacy identifiers across path parameters, PUT bodies and responses without changing POST generation or rewriting stored records |
| PostgreSQL | Durable storage, transactional guarantees, and relational constraints |
| Repository pattern | Keeps HTTP handling separate from persistence logic |
| Unique index on `LOWER(vin)` | Enforces case-insensitive uniqueness even during concurrent inserts |
| Parameterized SQL | Separates user-supplied values from executable SQL |
| Connection context managers | Commit on success, roll back on failure, and close connections |
| `Decimal` + `NUMERIC(12,2)` | Avoids binary floating-point errors for monetary values |
| Environment-based configuration | Keeps database credentials outside source control |

### Assumptions and scope

- VIN is the primary key. `VehicleCreate` validates the seven supplied attributes; the POST handler generates a VIN using `uuid4().hex[:17].upper()` and constructs a complete `Vehicle` before insertion. PostgreSQL enforces case-insensitive uniqueness; the handler retries on uniqueness violations up to five attempts.
- VIN is immutable; a PUT request replaces the other attributes and requires a matching VIN in its body.
- Generated VINs are 17-character synthetic application identifiers, not manufacturer-issued VINs. Existing VINs may contain 1–17 ASCII alphanumeric characters or exactly 32 ASCII hexadecimal characters (the format generated by an earlier version). Shared validation constants in `models.py` keep the complete vehicle model and URL path constraints aligned. Legacy IDs and URLs remain unchanged, with no database migration required for those formats. POST continues to generate only 17-character uppercase hexadecimal IDs and rejects all client-supplied VINs. The API does not enforce international VIN check-digit or manufacturer rules.
- Request bodies that cannot represent a vehicle object return 400; JSON objects with invalid attributes return 422. This is the chosen interpretation of the exercise’s error classification.
- Supabase provides managed PostgreSQL hosting but the application does not depend on Supabase-specific APIs.
- The service is intended for local evaluation; authentication and authorization are not implemented.

### Future improvements

Connection pooling, pagination, authentication, consistent error schemas, database migrations and additional database constraints, isolated test infrastructure, CI, containerization, and operational monitoring.

---

<div align="center">

Built with Python, FastAPI & PostgreSQL.

</div>
