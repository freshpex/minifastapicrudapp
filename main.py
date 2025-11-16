from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Optional
from datetime import datetime
from bson import ObjectId
from models import RawMaterialCreate, RawMaterialUpdate, RawMaterialResponse
from database import get_raw_materials_collection

app = FastAPI(
    title="Kitchen Raw Materials API",
    description="A CRUD API for managing kitchen raw materials inventory",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

collection = get_raw_materials_collection()

def raw_material_helper(raw_material) -> dict:
    """Convert MongoDB document to dict"""
    return {
        "id": str(raw_material["_id"]),
        "name": raw_material["name"],
        "quantity": raw_material["quantity"],
        "unit": raw_material["unit"],
        "supplier": raw_material.get("supplier"),
        "cost": raw_material.get("cost"),
        "minStockLevel": raw_material.get("minStockLevel"),
        "description": raw_material.get("description"),
        "status": raw_material.get("status", "active"),
        "createdAt": raw_material.get("createdAt"),
        "updatedAt": raw_material.get("updatedAt"),
        "createdBy": raw_material["createdBy"],
        "updatedBy": raw_material.get("updatedBy"),
        "lastStockUpdate": raw_material.get("lastStockUpdate")
    }

@app.get("/", tags=["Root"])
async def root():
    return {
        "message": "Welcome to Kitchen Raw Materials Inventory API",
        "docs": "/docs",
        "version": "1.0.0"
    }

@app.post("/raw-materials", response_model=RawMaterialResponse, status_code=status.HTTP_201_CREATED, tags=["Raw Materials"])
async def create_raw_material(raw_material: RawMaterialCreate):
    """Create a new raw material entry"""
    material_dict = raw_material.model_dump()
    material_dict["createdAt"] = datetime.utcnow()
    material_dict["updatedAt"] = datetime.utcnow()
    material_dict["lastStockUpdate"] = datetime.utcnow()
    
    result = collection.insert_one(material_dict) # insert the created raw material into the database
    created_material = collection.find_one({"_id": result.inserted_id})
    
    return raw_material_helper(created_material)

@app.get("/raw-materials", response_model=List[RawMaterialResponse], tags=["Raw Materials"])
async def get_all_raw_materials(
    status: Optional[str] = None, # filter by status
    supplier: Optional[str] = None,
    limit: int = 100,
    skip: int = 0
):
    """Get all raw materials with filtering"""
    query = {}
    
    if status: # filter by status if its provided
        query["status"] = status
    if supplier:
        query["supplier"] = supplier
    
    materials = []
    for material in collection.find(query).skip(skip).limit(limit):
        materials.append(raw_material_helper(material))
    
    return materials

@app.get("/raw-materials/{material_id}", response_model=RawMaterialResponse, tags=["Raw Materials"])
async def get_raw_material(material_id: str):
    """Get a specific raw material by ID"""
    if not ObjectId.is_valid(material_id): # check for valid id
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid material ID format"
        )
    
    material = collection.find_one({"_id": ObjectId(material_id)}) # find the material by id on the database
    
    if not material: # if not found raise error
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Raw material with ID {material_id} not found"
        )
    
    return raw_material_helper(material)

@app.put("/raw-materials/{material_id}", response_model=RawMaterialResponse, tags=["Raw Materials"])
async def update_raw_material(material_id: str, raw_material: RawMaterialUpdate):
    """Update a raw material data"""
    if not ObjectId.is_valid(material_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid material ID format"
        )
    
    # Check if material exists
    existing_material = collection.find_one({"_id": ObjectId(material_id)})
    if not existing_material:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Raw material with ID {material_id} not found"
        )
    
    # Prepare the updated data
    update_data = raw_material.dict(exclude_unset=True)
    
    if update_data:
        update_data["updatedAt"] = datetime.utcnow()
        
        # Also wil update lastStockUpdate if quantity is being updated
        if "quantity" in update_data:
            update_data["lastStockUpdate"] = datetime.utcnow()
        
        collection.update_one(
            {"_id": ObjectId(material_id)},
            {"$set": update_data}
        )
    
    updated_material = collection.find_one({"_id": ObjectId(material_id)})
    return raw_material_helper(updated_material)

@app.delete("/raw-materials/{material_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Raw Materials"])
async def delete_raw_material(material_id: str):
    """Delete a raw material data"""
    if not ObjectId.is_valid(material_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid material ID format"
        )
    
    result = collection.delete_one({"_id": ObjectId(material_id)})
    
    if result.deleted_count == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Raw material with ID {material_id} not found"
        )
    
    return None

@app.get("/raw-materials/low-stock/alerts", response_model=List[RawMaterialResponse], tags=["Raw Materials"])
async def get_low_stock_materials():
    """Get all materials that are below their minimum stock level"""
    materials = []
    
    for material in collection.find({"minStockLevel": {"$exists": True}}):
        if material.get("minStockLevel") and material.get("quantity", 0) < material.get("minStockLevel", 0):
            materials.append(raw_material_helper(material))
    
    return materials

# Vercel serverless function handler
app = app

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
