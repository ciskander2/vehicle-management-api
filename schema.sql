CREATE TABLE IF NOT EXISTS vehicle (
    vin TEXT PRIMARY KEY,
    manufacturer_name TEXT NOT NULL,
    description TEXT NOT NULL,
    horsepower INTEGER NOT NULL,
    model_name TEXT NOT NULL,
    model_year INTEGER NOT NULL,
    purchase_price NUMERIC(12, 2) NOT NULL,
    fuel_type TEXT NOT NULL
);

CREATE UNIQUE INDEX IF NOT EXISTS vehicle_vin_unique_ci
ON vehicle (LOWER(vin));