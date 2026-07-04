from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import OperationalError
from .database import engine, Base, get_db, SessionLocal
from . import models, schemas
import time
import os

app = FastAPI(
    title="Shipment Tracking API",
    description="API to track shipment information by ID, demonstrating SQLAlchemy ORM query optimization using .first().",
    version="1.0.0",
)

def create_db_and_tables():
    """Creates all database tables defined in models.py if they don't exist."""
    print("Attempting to connect to database and create tables...")
    try:
        # Ensure the database itself exists (if using a DB user that can create DBs)
        # For many setups, you might need to create the database manually via `CREATE DATABASE shipment_db;`
        # before running this application.
        Base.metadata.create_all(bind=engine)
        print("Database tables created or already exist.")
    except OperationalError as e:
        print(f"Error connecting to database or creating tables: {e}")
        print("Please ensure your MySQL server is running and database 'shipment_db' exists (or user has privileges to create it).")
        # sys.exit(1) # Exit application if DB connection fails on startup
    except Exception as e:
        print(f"An unexpected error occurred during database table creation: {e}")
        # sys.exit(1)

def seed_data(db: Session, num_records: int = 100000):
    """Seeds the database with a specified number of dummy shipment records."""
    print(f"Checking for existing records to seed {num_records} shipments...")
    existing_count = db.query(models.Shipment).count()
    if existing_count >= num_records:
        print(f"Database already contains {existing_count} records. Skipping seeding.")
        return

    print(f"Seeding {num_records - existing_count} new shipment records...")
    start_time = time.time()
    batch_size = 5000 # Commit in batches for better performance with large inserts
    for i in range(existing_count, num_records):
        new_shipment = models.Shipment(
            status="Delivered" if i % 5 == 0 else "In Transit",
            description=f"Package {i+1} for customer XYZ. Tracking ID: S-{i+1}"
        )
        db.add(new_shipment)
        if (i + 1) % batch_size == 0:
            db.commit()
            print(f"Seeded {i+1} records...")
    db.commit() # Commit any remaining records
    end_time = time.time()
    print(f"Seeding {num_records} records finished in {end_time - start_time:.2f} seconds.")

@app.on_event("startup")
async def startup_event():
    """Runs on application startup to create tables and seed data."""
    create_db_and_tables()
    db = SessionLocal() # Get a session for seeding
    try:
        seed_data(db)
    finally:
        db.close()


@app.get("/shipments/{shipment_id}", response_model=schemas.ShipmentResponse, status_code=status.HTTP_200_OK)
async def read_shipment(shipment_id: int, db: Session = Depends(get_db)):
    """
    Retrieve details of a single shipment by its ID.

    This endpoint demonstrates the optimal query strategy using `.filter()` and `.first()`
    to efficiently check for a record's existence and retrieve its data,
    minimizing memory usage and database load.
    """
    # Log the start time for internal performance measurement (optional)
    # start_time = time.perf_counter()

    # Optimal approach: Use .filter() combined with .first()
    # This translates to SQL like: SELECT ... FROM shipments WHERE id = :shipment_id LIMIT 1;
    # The database stops searching as soon as it finds the first match.
    shipment = db.query(models.Shipment).filter(models.Shipment.id == shipment_id).first()

    # Log the end time (optional)
    # end_time = time.perf_counter()
    # print(f"Query for shipment_id {shipment_id} took {end_time - start_time:.6f} seconds.")

    if shipment is None:
        # Raise an HTTPException, which FastAPI converts into a clean JSON error response
        # without exposing internal stack traces.
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Shipment with ID {shipment_id} not found."
        )
    
    # If shipment is found, return it. Pydantic's response_model will handle serialization.
    return shipment
