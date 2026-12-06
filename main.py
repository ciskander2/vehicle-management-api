
import json
from typing import Annotated

from fastapi import FastAPI, HTTPException, Request, Response, Path
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from psycopg.errors import UniqueViolation

from models import (
    Vehicle,
    VehicleCreate,
    generate_vin,
    VIN_PATTERN,
    VIN_MAX_LENGTH
)
import repository


app = FastAPI(
    title="Vehicle Management API",
    description="REST API for managing vehicle records",
    version="1.0.0"
)


VINPath = Annotated[
    str,
    Path(
        min_length=1,
        max_length=VIN_MAX_LENGTH,
        pattern=VIN_PATTERN
    )
]


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError
):
    errors = exc.errors()
    status_code = 422

    if request.method in ("POST", "PUT"):
        try:
            body = await request.body()
            parsed_body = json.loads(body)

            if not isinstance(parsed_body, dict):
                status_code = 400

        except (ValueError, UnicodeError):
            status_code = 400

    if any(
        error["type"] == "json_invalid"
        for error in errors
    ):
        status_code = 400

    return JSONResponse(
        status_code=status_code,
        content={
            "detail": [
                {
                    "location": error["loc"],
                    "message": error["msg"],
                    "type": error["type"]
                }
                for error in errors
            ]
        }
    )


@app.get("/vehicle", response_model=list[Vehicle])
def get_all_vehicles():
    return repository.get_all_vehicles()


@app.get("/vehicle/{vin}", response_model=Vehicle)
def get_vehicle(vin: VINPath):
    vehicle = repository.get_vehicle(vin)

    if vehicle is None:
        raise HTTPException(
            status_code=404,
            detail="Vehicle not found"
        )

    return vehicle


@app.post("/vehicle", status_code=201, response_model=Vehicle)
def create_vehicle(vehicle: VehicleCreate):
    for _ in range(5):
        new_vehicle = Vehicle(
            vin=generate_vin(),
            **vehicle.model_dump()
        )

        try:
            return repository.create_vehicle(new_vehicle)

        except UniqueViolation:
            continue

    raise HTTPException(
        status_code=503,
        detail="Unable to allocate a unique vehicle identifier"
    )


@app.put("/vehicle/{vin}", response_model=Vehicle)
def update_vehicle(vin: VINPath, vehicle: Vehicle):
    if vin.lower() != vehicle.vin.lower():
        raise HTTPException(
            status_code=422,
            detail="VIN in the URL must match the request body"
        )

    updated_vehicle = repository.update_vehicle(vin, vehicle)

    if updated_vehicle is None:
        raise HTTPException(
            status_code=404,
            detail="Vehicle not found"
        )

    return updated_vehicle


@app.delete("/vehicle/{vin}", status_code=204)
def delete_vehicle(vin: VINPath):
    deleted = repository.delete_vehicle(vin)

    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="Vehicle not found"
        )

    return Response(status_code=204)
