# Kitchen Raw Materials Inventory API

A simple FastAPI CRUD application for managing kitchen raw materials inventory with MongoDB.

## Features

- ✅ Create, Read, Update, Delete (CRUD) operations for raw materials
- ✅ MongoDB integration with PyMongo
- ✅ Low stock alerts
- ✅ Filter by status and supplier
- ✅ Pagination support
- ✅ Auto-generated API documentation (Swagger UI)

## Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Environment Variables

Your `.env` file is already configured with MongoDB connection details.

### 3. Run the Application

```bash
python main.py
```

Or using uvicorn directly:

```bash
uvicorn main:app --reload
```

The API will be available at: `http://localhost:8000`

## API Documentation

Once the server is running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## API Endpoints

### Raw Materials

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Root endpoint with API info |
| POST | `/raw-materials` | Create a new raw material |
| GET | `/raw-materials` | Get all raw materials (supports filtering) |
| GET | `/raw-materials/{id}` | Get a specific raw material |
| PUT | `/raw-materials/{id}` | Update a raw material |
| DELETE | `/raw-materials/{id}` | Delete a raw material |
| GET | `/raw-materials/low-stock/alerts` | Get materials below minimum stock |

## Example Usage

### Create a Raw Material

```bash
curl -X POST "http://localhost:8000/raw-materials" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Flour",
    "quantity": 50,
    "unit": "kg",
    "supplier": "ABC Supplies",
    "cost": 2500.50,
    "minStockLevel": 10,
    "description": "All-purpose flour",
    "status": "active",
    "createdBy": "admin"
  }'
```

### Get All Raw Materials

```bash
curl "http://localhost:8000/raw-materials"
```

### Update a Raw Material

```bash
curl -X PUT "http://localhost:8000/raw-materials/{material_id}" \
  -H "Content-Type: application/json" \
  -d '{
    "quantity": 30,
    "updatedBy": "admin"
  }'
```

### Delete a Raw Material

```bash
curl -X DELETE "http://localhost:8000/raw-materials/{material_id}"
```

## Data Model

### Raw Material Fields

- `name` (string, required): Name of the raw material
- `quantity` (number, required): Current quantity (≥ 0)
- `unit` (enum, required): Unit of measurement (kg, g, l, ml, pcs, bag, box, bottle, pack)
- `supplier` (string, optional): Supplier name
- `cost` (number, optional): Cost per unit (≥ 0)
- `minStockLevel` (number, optional): Minimum stock level for alerts (≥ 0)
- `description` (string, optional): Additional description
- `status` (enum, optional): Status (active, depleted, discontinued) - default: active
- `createdBy` (string, required): User who created the entry
- `updatedBy` (string, optional): User who last updated the entry
- `createdAt` (datetime, auto): Creation timestamp
- `updatedAt` (datetime, auto): Last update timestamp
- `lastStockUpdate` (datetime, auto): Last stock quantity update timestamp

## Project Structure

```
minifastapicrudapp/
├── .env                 # Environment variables
├── main.py             # FastAPI application
├── models.py           # Pydantic models
├── database.py         # MongoDB connection
├── requirements.txt    # Python dependencies
└── README.md          # This file
```

## Technologies Used

- **FastAPI**: Modern, fast web framework for building APIs
- **MongoDB**: NoSQL database
- **PyMongo**: MongoDB driver for Python
- **Pydantic**: Data validation using Python type annotations
- **Uvicorn**: ASGI server

## Notes

- The app uses UTC timestamps for all datetime fields
- MongoDB ObjectId is automatically generated for each document
- CORS is enabled for all origins (adjust in production)
- The API includes automatic request validation and error handling
