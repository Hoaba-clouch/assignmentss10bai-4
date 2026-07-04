from sqlalchemy import Column, Integer, String, DateTime, func
from sqlalchemy.ext.declarative import declarative_base # For older SQLAlchemy, but Base is imported from database.py now
from .database import Base # Import Base from our database configuration

class Shipment(Base):
    __tablename__ = "shipments" # Define table name

    # Define columns
    id = Column(Integer, primary_key=True, index=True)
    status = Column(String(50), default="Pending")
    description = Column(String(255), nullable=True)
    created_at = Column(DateTime, server_default=func.now()) # Automatically set on creation
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now()) # Automatically updated on modification

    def __repr__(self):
        return f"<Shipment(id={self.id}, status='{self.status}')>"
