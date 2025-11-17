from pydantic import BaseModel, Field, field_validator
from typing import Optional
from datetime import datetime
from enum import Enum
from sqlalchemy import Column, Integer, String, Float, DateTime, Enum as SQLEnum
from database import Base

class UnitEnum(str, Enum): # the accepted units for different type of raw materials that will be added
    kg = "kg"
    g = "g"
    l = "l"
    ml = "ml"
    pcs = "pcs"
    bag = "bag"
    box = "box"
    bottle = "bottle"
    pack = "pack"

class StatusEnum(str, Enum): #if it is available or not
    active = "active"
    depleted = "depleted"
    discontinued = "discontinued"

# SQLAlchemy ORM Model for PostgreSQL
class RawMaterialDB(Base):
    __tablename__ = "raw_materials"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    quantity = Column(Float, nullable=False)
    unit = Column(SQLEnum(UnitEnum), nullable=False)
    supplier = Column(String, nullable=True)
    cost = Column(Float, nullable=True)
    minStockLevel = Column(Float, nullable=True)
    description = Column(String, nullable=True)
    status = Column(SQLEnum(StatusEnum), default=StatusEnum.active)
    createdAt = Column(DateTime, default=datetime.utcnow)
    updatedAt = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    createdBy = Column(String, nullable=False)
    updatedBy = Column(String, nullable=True)
    lastStockUpdate = Column(DateTime, default=datetime.utcnow)

# Pydantic Models for API validation
class RawMaterialBase(BaseModel): # the columns in the database
    name: str
    quantity: float = Field(ge=0)
    unit: UnitEnum
    supplier: Optional[str] = None
    cost: Optional[float] = Field(default=None, ge=0)
    minStockLevel: Optional[float] = Field(default=None, ge=0)
    description: Optional[str] = None
    status: StatusEnum = StatusEnum.active

class RawMaterialCreate(RawMaterialBase):
    createdBy: str

class RawMaterialUpdate(BaseModel): # the model for updating the database
    name: Optional[str] = None
    quantity: Optional[float] = None
    unit: Optional[UnitEnum] = None
    supplier: Optional[str] = None
    cost: Optional[float] = None
    minStockLevel: Optional[float] = None
    description: Optional[str] = None
    status: Optional[StatusEnum] = None
    updatedBy: Optional[str] = None
    
    @field_validator('quantity', 'cost', 'minStockLevel')
    @classmethod
    def check_non_negative(cls, v): # validate that the values are non-negative integers before bein processed
        if v is not None and v < 0:
            raise ValueError('must be non-negative')
        return v

class RawMaterialResponse(RawMaterialBase):
    id: str
    createdAt: datetime
    updatedAt: datetime
    createdBy: str
    updatedBy: Optional[str] = None
    lastStockUpdate: Optional[datetime] = None

    class Config:
        from_attributes = True
