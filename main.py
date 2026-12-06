
import json

from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from psycopg.errors import UniqueViolation

from models import Vehicle, VehicleCreate
import repository


app = FastAPI(
    title="Vehicle Management API",
    description="REST API for managing vehicle records",
    version="1.0.0"
)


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
            json.loads(body)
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
def get_vehicle(vin: str):
    vehicle = repository.get_vehicle(vin)

    if vehicle is None:
        raise HTTPException(
            status_code=404,
            detail="Vehicle not found"
        )

    return vehicle


@app.post("/vehicle", status_code=201, response_model=Vehicle)
def create_vehicle(vehicle: VehicleCreate):
    try:
        return repository.create_vehicle(vehicle)
    except UniqueViolation:
        raise HTTPException(
            status_code=422,
            detail="A vehicle with this VIN already exists"
        )


@app.put("/vehicle/{vin}", response_model=Vehicle)
def update_vehicle(vin: str, vehicle: Vehicle):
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
def delete_vehicle(vin: str):
    deleted = repository.delete_vehicle(vin)

    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="Vehicle not found"
        )

    return Response(status_code=204)
