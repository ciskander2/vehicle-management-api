from database import get_connection
from models import Vehicle


def get_all_vehicles():
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM vehicle ORDER BY vin")
            return cur.fetchall()


def get_vehicle(vin: str):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT * FROM vehicle WHERE LOWER(vin) = LOWER(%s)",
                (vin,)
            )
            return cur.fetchone()


def create_vehicle(vehicle: Vehicle):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO vehicle (
                    vin,
                    manufacturer_name,
                    description,
                    horsepower,
                    model_name,
                    model_year,
                    purchase_price,
                    fuel_type
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                RETURNING *
                """,
                (
                    vehicle.vin,
                    vehicle.manufacturer_name,
                    vehicle.description,
                    vehicle.horsepower,
                    vehicle.model_name,
                    vehicle.model_year,
                    vehicle.purchase_price,
                    vehicle.fuel_type
                )
            )
            return cur.fetchone()


def update_vehicle(vin: str, vehicle: Vehicle):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                UPDATE vehicle
                SET manufacturer_name = %s,
                    description = %s,
                    horsepower = %s,
                    model_name = %s,
                    model_year = %s,
                    purchase_price = %s,
                    fuel_type = %s
                WHERE LOWER(vin) = LOWER(%s)
                RETURNING *
                """,
                (
                    vehicle.manufacturer_name,
                    vehicle.description,
                    vehicle.horsepower,
                    vehicle.model_name,
                    vehicle.model_year,
                    vehicle.purchase_price,
                    vehicle.fuel_type,
                    vin
                )
            )
            return cur.fetchone()


def delete_vehicle(vin: str):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "DELETE FROM vehicle WHERE LOWER(vin) = LOWER(%s)",
                (vin,)
            )
            return cur.rowcount > 0