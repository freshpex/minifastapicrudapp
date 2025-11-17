from fastapi import FastAPI, HTTPException, status, Depends
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Optional
from datetime import datetime
from sqlalchemy.orm import Session
from models import RawMaterialCreate, RawMaterialUpdate, RawMaterialResponse, RawMaterialDB
from database import get_db, engine, Base

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Kitchen Raw Materials API",
    description="A CRUD API for managing kitchen raw materials inventory with PostgreSQL",
    version="2.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/", tags=["Root"])
async def root():
    return {
        "message": "Welcome to Kitchen Raw Materials Inventory API",
        "docs": "/docs",
        "version": "2.0.0",
        "database": "PostgreSQL"
    }

@app.post("/raw-materials", response_model=RawMaterialResponse, status_code=status.HTTP_201_CREATED, tags=["Raw Materials"])
async def create_raw_material(raw_material: RawMaterialCreate, db: Session = Depends(get_db)):
    """Create a new raw material entry"""
    db_material = RawMaterialDB(
        name=raw_material.name,
        quantity=raw_material.quantity,
        unit=raw_material.unit,
        supplier=raw_material.supplier,
        cost=raw_material.cost,
        minStockLevel=raw_material.minStockLevel,
        description=raw_material.description,
        status=raw_material.status,
        createdBy=raw_material.createdBy,
        createdAt=datetime.utcnow(),
        updatedAt=datetime.utcnow(),
        lastStockUpdate=datetime.utcnow()
    )
    
    db.add(db_material)
    db.commit()
    db.refresh(db_material)
    
    return RawMaterialResponse(
        id=str(db_material.id),
        name=db_material.name,
        quantity=db_material.quantity,
        unit=db_material.unit,
        supplier=db_material.supplier,
        cost=db_material.cost,
        minStockLevel=db_material.minStockLevel,
        description=db_material.description,
        status=db_material.status,
        createdAt=db_material.createdAt,
        updatedAt=db_material.updatedAt,
        createdBy=db_material.createdBy,
        updatedBy=db_material.updatedBy,
        lastStockUpdate=db_material.lastStockUpdate
    )

@app.get("/raw-materials", response_model=List[RawMaterialResponse], tags=["Raw Materials"])
async def get_all_raw_materials(
    status: Optional[str] = None, # filter by status
    supplier: Optional[str] = None,
    limit: int = 100,
    skip: int = 0,
    db: Session = Depends(get_db)
):
    """Get all raw materials with filtering"""
    query = db.query(RawMaterialDB)
    
    if status: # filter by status if its provided
        query = query.filter(RawMaterialDB.status == status)
    if supplier:
        query = query.filter(RawMaterialDB.supplier == supplier)
    
    materials = query.offset(skip).limit(limit).all()
    
    return [
        RawMaterialResponse(
            id=str(m.id),
            name=m.name,
            quantity=m.quantity,
            unit=m.unit,
            supplier=m.supplier,
            cost=m.cost,
            minStockLevel=m.minStockLevel,
            description=m.description,
            status=m.status,
            createdAt=m.createdAt,
            updatedAt=m.updatedAt,
            createdBy=m.createdBy,
            updatedBy=m.updatedBy,
            lastStockUpdate=m.lastStockUpdate
        )
        for m in materials
    ]

@app.get("/raw-materials/{material_id}", response_model=RawMaterialResponse, tags=["Raw Materials"])
async def get_raw_material(material_id: int, db: Session = Depends(get_db)):
    """Get a specific raw material by ID"""
    material = db.query(RawMaterialDB).filter(RawMaterialDB.id == material_id).first()
    
    if not material: # if not found raise error
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Raw material with ID {material_id} not found"
        )
    
    return RawMaterialResponse(
        id=str(material.id),
        name=material.name,
        quantity=material.quantity,
        unit=material.unit,
        supplier=material.supplier,
        cost=material.cost,
        minStockLevel=material.minStockLevel,
        description=material.description,
        status=material.status,
        createdAt=material.createdAt,
        updatedAt=material.updatedAt,
        createdBy=material.createdBy,
        updatedBy=material.updatedBy,
        lastStockUpdate=material.lastStockUpdate
    )

@app.put("/raw-materials/{material_id}", response_model=RawMaterialResponse, tags=["Raw Materials"])
async def update_raw_material(material_id: int, raw_material: RawMaterialUpdate, db: Session = Depends(get_db)):
    """Update a raw material data"""
    db_material = db.query(RawMaterialDB).filter(RawMaterialDB.id == material_id).first()
    
    if not db_material:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Raw material with ID {material_id} not found"
        )
    
    # Prepare the updated data
    update_data = raw_material.model_dump(exclude_unset=True)
    
    for field, value in update_data.items():
        setattr(db_material, field, value)
    
    db_material.updatedAt = datetime.utcnow()
    
    # Also will update lastStockUpdate if quantity is being updated
    if "quantity" in update_data:
        db_material.lastStockUpdate = datetime.utcnow()
    
    db.commit()
    db.refresh(db_material)
    
    return RawMaterialResponse(
        id=str(db_material.id),
        name=db_material.name,
        quantity=db_material.quantity,
        unit=db_material.unit,
        supplier=db_material.supplier,
        cost=db_material.cost,
        minStockLevel=db_material.minStockLevel,
        description=db_material.description,
        status=db_material.status,
        createdAt=db_material.createdAt,
        updatedAt=db_material.updatedAt,
        createdBy=db_material.createdBy,
        updatedBy=db_material.updatedBy,
        lastStockUpdate=db_material.lastStockUpdate
    )

@app.delete("/raw-materials/{material_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Raw Materials"])
async def delete_raw_material(material_id: int, db: Session = Depends(get_db)):
    """Delete a raw material data"""
    db_material = db.query(RawMaterialDB).filter(RawMaterialDB.id == material_id).first()
    
    if not db_material:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Raw material with ID {material_id} not found"
        )
    
    db.delete(db_material)
    db.commit()
    
    return None

@app.get("/raw-materials/low-stock/alerts", response_model=List[RawMaterialResponse], tags=["Raw Materials"])
async def get_low_stock_materials(db: Session = Depends(get_db)):
    """Get all materials that are below their minimum stock level"""
    materials = db.query(RawMaterialDB).filter(
        RawMaterialDB.minStockLevel.isnot(None),
        RawMaterialDB.quantity < RawMaterialDB.minStockLevel
    ).all()
    
    return [
        RawMaterialResponse(
            id=str(m.id),
            name=m.name,
            quantity=m.quantity,
            unit=m.unit,
            supplier=m.supplier,
            cost=m.cost,
            minStockLevel=m.minStockLevel,
            description=m.description,
            status=m.status,
            createdAt=m.createdAt,
            updatedAt=m.updatedAt,
            createdBy=m.createdBy,
            updatedBy=m.updatedBy,
            lastStockUpdate=m.lastStockUpdate
        )
        for m in materials
    ]

# Vercel serverless function handler
app = app

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
