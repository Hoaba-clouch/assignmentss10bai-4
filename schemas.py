from pydantic import BaseModel
from datetime import datetime
from typing import Optional

# Base schema for Shipment properties that might be common for input/output
class ShipmentBase(BaseModel):
    status: str = "Pending"
    description: Optional[str] = None

# Schema for creating a new shipment (inherits from ShipmentBase)
class ShipmentCreate(ShipmentBase):
    pass

# Schema for the response when retrieving a shipment
# Includes database-generated fields like id, created_at, updated_at
class ShipmentResponse(ShipmentBase):
    id: int
    created_at: datetime
    updated_at: datetime

    # Pydantic's ORM mode allows it to work with SQLAlchemy models
    # It tells Pydantic to read data from ORM objects (like Shipment model) as well as dicts
    class Config:
        orm_mode = True
        # Optional: json_encoders allows custom serialization for types
        # json_encoders = {
        #     datetime: lambda dt: dt.isoformat() + "Z" # Example to append Z for UTC
        # }
