import json

from fastapi import FastAPI, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from psycopg import OperationalError
from psycopg.errors import UniqueViolation
from starlette.exceptions import HTTPException as StarletteHTTPException

import repository
from models import Vehicle, VehicleCreate, generate_vin, is_valid_vin

app = FastAPI(
    title="Vehicle Management API",
    description="REST API for managing vehicle records",
    version="1.1.0",
)


class ApiError(Exception):
    """Raised by routes; rendered with the same shape as validation errors."""

    def __init__(self, status_code: int, message: str, error_type: str):
        self.status_code = status_code
        self.message = message
        self.error_type = error_type


def error_response(status_code: int, errors: list[dict]) -> JSONResponse:
    # Every error body: {"detail": [{"location": [...], "message", "type"}]}
    return JSONResponse(status_code=status_code, content={"detail": errors})


def single_error(status_code: int, message: str, error_type: str):
    return error_response(
        status_code,
        [{"location": [], "message": message, "type": error_type}],
    )


@app.exception_handler(ApiError)
async def api_error_handler(request: Request, exc: ApiError):
    return single_error(exc.status_code, exc.message, exc.error_type)


@app.exception_handler(StarletteHTTPException)
async def http_error_handler(request: Request, exc: StarletteHTTPException):
    types = {404: "not_found", 405: "method_not_allowed"}
    return single_error(
        exc.status_code, str(exc.detail), types.get(exc.status_code, "http_error")
    )


@app.exception_handler(OperationalError)
async def database_unavailable_handler(request: Request, exc: OperationalError):
    return single_error(503, "Database unavailable", "service_unavailable")


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request, exc: RequestValidationError
):
    """400 when the body cannot be parsed as a JSON object, else 422."""
    errors = exc.errors()
    status_code = 422

    if request.method in ("POST", "PUT"):
        try:
            parsed_body = json.loads(await request.body())
            if not isinstance(parsed_body, dict):
                status_code = 400
        except (ValueError, UnicodeError):
            status_code = 400

        if any(error["type"] == "json_invalid" for error in errors):
            status_code = 400

    return error_response(
        status_code,
        [
            {"location": e["loc"], "message": e["msg"], "type": e["type"]}
            for e in errors
        ],
    )


def vehicle_not_found() -> ApiError:
    return ApiError(404, "Vehicle not found", "not_found")


def require_valid_vin(vin: str) -> str:
    """A VIN that can't possibly exist is simply 'not found'."""
    if not is_valid_vin(vin):
        raise vehicle_not_found()
    return vin


@app.get("/vehicle", response_model=list[Vehicle])
def get_all_vehicles():
    return repository.get_all_vehicles()


@app.get("/vehicle/{vin}", response_model=Vehicle)
def get_vehicle(vin: str):
    vehicle = repository.get_vehicle(require_valid_vin(vin))
    if vehicle is None:
        raise vehicle_not_found()
    return vehicle


@app.post("/vehicle", status_code=201, response_model=Vehicle)
def create_vehicle(vehicle: VehicleCreate):
    attributes = vehicle.model_dump(exclude={"vin"})

    # Client supplied a VIN: use it; a duplicate (any letter case) is a 409.
    if "vin" in vehicle.model_fields_set:
        try:
            return repository.create_vehicle(
                Vehicle(vin=vehicle.vin, **attributes)
            )
        except UniqueViolation:
            raise ApiError(
                409,
                "A vehicle with this VIN already exists",
                "duplicate_vin",
            )

    # No VIN supplied: generate one, retrying on the (very unlikely) collision.
    for _ in range(5):
        try:
            return repository.create_vehicle(
                Vehicle(vin=generate_vin(), **attributes)
            )
        except UniqueViolation:
            continue
    raise ApiError(
        503,
        "Unable to allocate a unique vehicle identifier",
        "service_unavailable",
    )


@app.put("/vehicle/{vin}", response_model=Vehicle)
def update_vehicle(vin: str, vehicle: Vehicle):
    require_valid_vin(vin)
    if vin.lower() != vehicle.vin.lower():
        raise ApiError(
            422, "VIN in the URL must match the request body", "vin_mismatch"
        )
    updated = repository.update_vehicle(vin, vehicle)
    if updated is None:
        raise vehicle_not_found()
    return updated


@app.delete("/vehicle/{vin}", status_code=204)
def delete_vehicle(vin: str):
    if not repository.delete_vehicle(require_valid_vin(vin)):
        raise vehicle_not_found()
    return Response(status_code=204)
