

\# Vehicle Management API



A RESTful web service for managing vehicle records, built using Python,

FastAPI, and PostgreSQL.



The application supports persistent CRUD operations, case-insensitive

VIN uniqueness, request validation, structured error responses, and

automated unit and component testing.



\## Features



\- Create, retrieve, update, and delete vehicle records.

\- Persistent storage using PostgreSQL.

\- Case-insensitive VIN uniqueness and lookups.

\- Request validation using Pydantic.

\- Decimal-based monetary values to preserve financial precision.

\- Parameterized SQL queries to prevent SQL injection.

\- Automatic transaction management and connection cleanup.

\- JSON-formatted error responses.

\- Interactive API documentation through Swagger UI.

\- 55 automated unit and component tests.



\## Technology Stack



| Technology | Purpose |

|---|---|

| Python 3.13 | Programming language |

| FastAPI | REST API framework |

| PostgreSQL | Relational database |

| Supabase | Managed PostgreSQL hosting |

| Psycopg 3 | PostgreSQL database driver |

| Pydantic | Data modeling and validation |

| Uvicorn | ASGI web server |

| Pytest | Automated testing |

| HTTPX | HTTP component testing |

| Python-dotenv | Environment configuration |



\## Architecture



The application separates HTTP request handling, data validation,

database operations, and connection management into distinct modules.



```text

Client / Swagger UI

&#x20;       |

&#x20;       v

&#x20;    main.py

&#x20; HTTP endpoints

&#x20; Error handling

&#x20;       |

&#x20;       v

&#x20;    models.py

&#x20; Data validation

&#x20;       |

&#x20;       v

&#x20;  repository.py

&#x20; Database operations

&#x20;       |

&#x20;       v

&#x20;   database.py

&#x20; Connection management

&#x20;       |

&#x20;       v

&#x20;   PostgreSQL

```



This separation of responsibilities improves maintainability,

testability, and extensibility.



\## Project Structure



```text

apollo-vehicle-api/

├── main.py

├── models.py

├── repository.py

├── database.py

├── schema.sql

├── requirements.txt

├── .env.example

├── .gitignore

├── README.md

└── tests/

&#x20;   ├── test\_models.py

&#x20;   └── test\_api.py

```



| File | Responsibility |

|---|---|

| main.py | API endpoints and HTTP error handling |

| models.py | Vehicle data model and validation rules |

| repository.py | Parameterized SQL queries and CRUD operations |

| database.py | Database connection management |

| schema.sql | Database schema and uniqueness constraints |

| requirements.txt | Python dependencies |

| .env.example | Environment configuration template |

| test\_models.py | Unit tests for data validation |

| test\_api.py | API and database component tests |



\## Getting Started



\### Prerequisites



\- Python 3.13 (the version used during development)

\- PostgreSQL or a hosted PostgreSQL service such as Supabase

\- Git

\- pip



\### 1. Clone the Repository



```bash

git clone <repository-url>

cd apollo-vehicle-api

```



\### 2. Create a Virtual Environment



Unix/macOS:



```bash

python3 -m venv .venv

source .venv/bin/activate

```



Windows Command Prompt:



```cmd

py -m venv .venv

.venv\\Scripts\\activate

```



\### 3. Install Dependencies



```bash

python -m pip install -r requirements.txt

```



\### 4. Configure the Database



Create a PostgreSQL database or provision a hosted PostgreSQL

database through Supabase.



Execute the SQL statements in schema.sql against the database.



For a local PostgreSQL instance with psql installed:



```bash

psql "$DATABASE\_URL" -f schema.sql

```



For Supabase, execute the contents of schema.sql using the

SQL Editor in the project dashboard.



\### 5. Configure Environment Variables



Create a .env file using the provided template.



Unix/macOS:



```bash

cp .env.example .env

```



Windows:



```cmd

copy .env.example .env

```



Set DATABASE\_URL to your PostgreSQL connection string:



```text

DATABASE\_URL=postgresql://username:password@host:5432/database\_name

```



When using Supabase, the session pooler connection string can

be used for networks that do not support direct IPv6 connections.



Special characters in connection-string passwords must be

URL-encoded.



Database credentials must not be committed to version control.



\### 6. Run the Application



```bash

python -m uvicorn main:app --port 8001

```



For development with automatic reloading:



```bash

python -m uvicorn main:app --reload --port 8001

```



The application will be available at:



\- API: http://localhost:8001

\- Swagger UI: http://localhost:8001/docs

\- OpenAPI specification: http://localhost:8001/openapi.json



\## Database Schema



The vehicle table contains the following attributes:



| Attribute | PostgreSQL Type | Description |

|---|---|---|

| vin | TEXT | Unique vehicle identifier |

| manufacturer\_name | TEXT | Vehicle manufacturer |

| description | TEXT | Vehicle description |

| horsepower | INTEGER | Engine horsepower |

| model\_name | TEXT | Vehicle model |

| model\_year | INTEGER | Vehicle model year |

| purchase\_price | NUMERIC(12,2) | Vehicle purchase price |

| fuel\_type | TEXT | Vehicle fuel type |



VIN serves as the primary key.



An additional unique index on LOWER(vin) enforces

case-insensitive uniqueness at the database level.



This prevents identifiers such as ABC123 and abc123 from

being stored as separate vehicles.



The purchase price uses NUMERIC(12,2) in PostgreSQL and Decimal

in Python to avoid floating-point precision errors.



\## API Endpoints



| Method | Endpoint | Description | Success Status |

|---|---|---|---|

| GET | /vehicle | Retrieve all vehicles | 200 OK |

| POST | /vehicle | Create a vehicle | 201 Created |

| GET | /vehicle/{vin} | Retrieve a specific vehicle | 200 OK |

| PUT | /vehicle/{vin} | Update an existing vehicle | 200 OK |

| DELETE | /vehicle/{vin} | Delete a vehicle | 204 No Content |



VIN lookups are case-insensitive.



\### Example Vehicle



```json

{

&#x20; "vin": "1HGCM82633A004352",

&#x20; "manufacturer\_name": "Honda",

&#x20; "description": "Four-door sedan",

&#x20; "horsepower": 192,

&#x20; "model\_name": "Accord",

&#x20; "model\_year": 2023,

&#x20; "purchase\_price": "28500.00",

&#x20; "fuel\_type": "Gasoline"

}

```



Purchase prices are serialized as JSON strings to preserve

decimal precision.



\### Create a Vehicle



```bash

curl -X POST http://localhost:8001/vehicle \\

&#x20; -H "Content-Type: application/json" \\

&#x20; -d '{

&#x20;   "vin": "1HGCM82633A004352",

&#x20;   "manufacturer\_name": "Honda",

&#x20;   "description": "Four-door sedan",

&#x20;   "horsepower": 192,

&#x20;   "model\_name": "Accord",

&#x20;   "model\_year": 2023,

&#x20;   "purchase\_price": "28500.00",

&#x20;   "fuel\_type": "Gasoline"

&#x20; }'

```



Expected status: 201 Created.



\### Retrieve All Vehicles



```bash

curl -i http://localhost:8001/vehicle

```



Expected status: 200 OK.



Returns an array of vehicle records, or an empty array when

no records exist.



\### Retrieve a Specific Vehicle



```bash

curl -i http://localhost:8001/vehicle/1HGCM82633A004352

```



Expected status: 200 OK.



\### Update a Vehicle



```bash

curl -X PUT http://localhost:8001/vehicle/1HGCM82633A004352 \\

&#x20; -H "Content-Type: application/json" \\

&#x20; -d '{

&#x20;   "vin": "1HGCM82633A004352",

&#x20;   "manufacturer\_name": "Honda",

&#x20;   "description": "Four-door sedan",

&#x20;   "horsepower": 192,

&#x20;   "model\_name": "Accord",

&#x20;   "model\_year": 2023,

&#x20;   "purchase\_price": "26000.00",

&#x20;   "fuel\_type": "Gasoline"

&#x20; }'

```



Expected status: 200 OK.



The VIN in the request body must match the VIN in the URL,

ignoring case.



\### Delete a Vehicle



```bash

curl -i -X DELETE \\

&#x20; http://localhost:8001/vehicle/1HGCM82633A004352

```



Expected status: 204 No Content.



A successful deletion returns an empty response body.



\## Request Validation



Incoming vehicle records are validated using Pydantic.



Validation rules include:



\- All eight vehicle attributes are required.

\- Null attributes are rejected.

\- String attributes must not be empty.

\- Surrounding whitespace is removed from string attributes.

\- Horsepower must be a nonnegative integer.

\- Model year must be between 1886 and the following calendar year.

\- Purchase price must be nonnegative.

\- Purchase price is limited to 12 digits and two decimal places.

\- Unexpected attributes are rejected.

\- Duplicate VINs are rejected regardless of letter case.



VIN validation currently requires a nonempty string rather than

enforcing the complete international VIN specification.



\## Error Handling



The application distinguishes malformed JSON requests from

semantically invalid vehicle data.



| Status Code | Description |

|---|---|

| 400 Bad Request | Malformed JSON request |

| 404 Not Found | Requested vehicle does not exist |

| 422 Unprocessable Entity | Invalid vehicle attributes, duplicate VIN, or VIN mismatch |



\### Malformed JSON



Example response with HTTP status 400:



```json

{

&#x20; "detail": \[

&#x20;   {

&#x20;     "location": \["body", 7],

&#x20;     "message": "JSON decode error",

&#x20;     "type": "json\_invalid"

&#x20;   }

&#x20; ]

}

```



\### Invalid Vehicle Attributes



Example response with HTTP status 422:



```json

{

&#x20; "detail": \[

&#x20;   {

&#x20;     "location": \["body", "horsepower"],

&#x20;     "message": "Input should be greater than or equal to 0",

&#x20;     "type": "greater\_than\_equal"

&#x20;   }

&#x20; ]

}

```



\### Duplicate VIN



Example response with HTTP status 422:



```json

{

&#x20; "detail": "A vehicle with this VIN already exists"

}

```



\### Vehicle Not Found



Example response with HTTP status 404:



```json

{

&#x20; "detail": "Vehicle not found"

}

```



\## Automated Testing



The project includes 55 automated test cases covering data

validation and API/database interactions.



| Test Suite | Test Cases |

|---|---:|

| Unit tests | 33 |

| Component tests | 22 |

| Total | 55 |



All 55 tests passed during development on Windows using

Python 3.13.5.



\### Run All Tests



```bash

python -m pytest -v

```



\### Run Unit Tests Only



```bash

python -m pytest tests/test\_models.py -v

```



The unit tests verify valid vehicle creation, invalid values,

null attributes, missing attributes, unexpected attributes,

and whitespace normalization.



These tests do not require a database connection.



\### Run Component Tests Only



```bash

python -m pytest tests/test\_api.py -v

```



The component tests verify:



\- Successful vehicle creation.

\- Retrieval of all vehicles.

\- Retrieval of individual vehicles.

\- Case-insensitive VIN lookup.

\- Case-insensitive duplicate VIN rejection.

\- Persistent vehicle updates.

\- Successful deletion with an empty response body.

\- Missing vehicle handling.

\- VIN mismatch handling.

\- Malformed JSON handling.

\- Invalid, null, and missing attribute handling.

\- Preservation of existing records after rejected updates.



Component tests require a configured PostgreSQL database

with the schema already initialized.



Tests generate randomized identifiers and clean up their own

test records after execution.



Use a dedicated development or testing database rather than

a production database.



A separately running Uvicorn server is not required because

the tests use FastAPI's TestClient.



\## Engineering Design Decisions



\### FastAPI



FastAPI was selected for its integration with Python type hints,

automatic request validation, and generated OpenAPI documentation.



\### PostgreSQL



PostgreSQL provides persistent relational storage, transactional

guarantees, decimal precision, and database-level uniqueness

constraints.



Supabase was used during development to simplify PostgreSQL

hosting. The application is not dependent on Supabase-specific

APIs and can connect to other PostgreSQL instances.



\### Repository Pattern



SQL operations are separated from HTTP endpoint logic.

This keeps the API layer focused on request handling while

centralizing database interactions.



\### Transaction Management



Psycopg connection context managers automatically commit

successful transactions, roll back failed transactions, and

close connections when operations complete.



\### Parameterized SQL



User-provided values are passed through query parameters rather

than interpolated directly into SQL statements.



This prevents user input from being interpreted as executable

SQL syntax.



\### Case-Insensitive VIN Uniqueness



Uniqueness is enforced at the database level rather than relying

solely on application-level checks. This prevents duplicate

identifiers even when concurrent requests attempt to insert them.



\### Identifier Management



VIN is treated as the natural primary key of a vehicle.

Clients provide the VIN when creating a vehicle, and the

database enforces its uniqueness.



VIN is immutable during updates. PUT replaces the vehicle's

other attributes without changing its identifier.



\### Monetary Precision



Decimal and NUMERIC are used instead of floating-point types

to preserve exact monetary values.



\## Security Considerations



\- Database credentials are loaded through environment variables.

\- Private environment files are excluded from version control.

\- SQL statements use parameterized queries.

\- Request data is validated before database operations.

\- Database constraints enforce identifier integrity.



The service does not currently implement authentication or

authorization. It is intended as a locally runnable coding

exercise rather than an internet-facing production service.



\## Limitations and Future Improvements



Potential improvements for a production deployment include:



\- Database connection pooling.

\- Pagination for large vehicle collections.

\- Authentication and authorization.

\- Structured application logging and operational monitoring.

\- Database migration tooling.

\- Stronger VIN format validation.

\- Consistent error-response schemas across all error categories.

\- Dedicated automated testing infrastructure.

\- More comprehensive database-level attribute constraints.

\- Containerized development and deployment.

\- Continuous integration for automated test execution.



These features are intentionally outside the current implementation

scope to keep the service focused on the core CRUD requirements.



