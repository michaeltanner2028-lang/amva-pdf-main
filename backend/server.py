from fastapi import FastAPI, APIRouter, HTTPException
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from typing import List
from datetime import datetime

# Import models and services
from models.barcode import (
    BarcodeGeneration, 
    BarcodeGenerationCreate, 
    BarcodeGenerationResponse,
    BarcodeHistory,
    DriverLicenseData
)
from services.barcode_service import PDF417BarcodeService

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app without a prefix
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Add your routes to the router instead of directly to app
@api_router.get("/")
async def root():
    return {"message": "PDF417 Barcode Generator API - Educational Use Only"}

@api_router.post("/barcode/generate", response_model=BarcodeGenerationResponse)
async def generate_barcode(request: BarcodeGenerationCreate):
    """Generate PDF417 barcode from driver license data"""
    
    try:
        # Validate driver data
        validation = PDF417BarcodeService.validate_driver_data(request.driver_data)
        if not validation['valid']:
            raise HTTPException(status_code=400, detail={
                "message": "Invalid driver license data",
                "errors": validation['errors']
            })
        
        # Generate barcode
        result = PDF417BarcodeService.generate_barcode(request.driver_data)
        
        if not result['success']:
            raise HTTPException(status_code=500, detail={
                "message": "Failed to generate barcode",
                "error": result['error']
            })
        
        # Create barcode generation record
        barcode_generation = BarcodeGeneration(
            driver_data=request.driver_data,
            aamva_raw_data=result['aamva_raw_data'],
            barcode_image_base64=result['barcode_image_base64']
        )
        
        # Save to database
        await db.barcode_generations.insert_one(barcode_generation.dict())
        
        # Return response
        return BarcodeGenerationResponse(
            id=barcode_generation.id,
            barcode_image_base64=barcode_generation.barcode_image_base64,
            aamva_raw_data=barcode_generation.aamva_raw_data,
            created_at=barcode_generation.created_at,
            driver_data=barcode_generation.driver_data,
            state_specifications=result.get('state_specifications')
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Error generating barcode: {str(e)}")
        raise HTTPException(status_code=500, detail={
            "message": "Internal server error",
            "error": str(e)
        })

@api_router.get("/barcode/history", response_model=List[BarcodeHistory])
async def get_barcode_history(limit: int = 20):
    """Get barcode generation history"""
    
    try:
        # Fetch recent barcode generations
        cursor = db.barcode_generations.find().sort("created_at", -1).limit(limit)
        generations = await cursor.to_list(length=limit)
        
        # Format response
        history = []
        for gen in generations:
            history.append(BarcodeHistory(
                id=gen['id'],
                license_number=gen['driver_data']['licenseNumber'],
                full_name=f"{gen['driver_data']['firstName']} {gen['driver_data']['lastName']}",
                created_at=gen['created_at'],
                generation_purpose=gen.get('generation_purpose', 'educational')
            ))
        
        return history
        
    except Exception as e:
        logging.error(f"Error fetching barcode history: {str(e)}")
        raise HTTPException(status_code=500, detail={
            "message": "Failed to fetch barcode history",
            "error": str(e)
        })

@api_router.get("/barcode/{barcode_id}", response_model=BarcodeGenerationResponse)
async def get_barcode_by_id(barcode_id: str):
    """Get specific barcode generation by ID"""
    
    try:
        # Find barcode generation
        generation = await db.barcode_generations.find_one({"id": barcode_id})
        
        if not generation:
            raise HTTPException(status_code=404, detail="Barcode generation not found")
        
        # Return response
        return BarcodeGenerationResponse(
            id=generation['id'],
            barcode_image_base64=generation['barcode_image_base64'],
            aamva_raw_data=generation['aamva_raw_data'],
            created_at=generation['created_at'],
            driver_data=DriverLicenseData(**generation['driver_data']),
            state_specifications=generation.get('state_specifications')
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Error fetching barcode: {str(e)}")
        raise HTTPException(status_code=500, detail={
            "message": "Failed to fetch barcode",
            "error": str(e)
        })

@api_router.delete("/barcode/history")
async def clear_barcode_history():
    """Clear all barcode generation history"""
    
    try:
        result = await db.barcode_generations.delete_many({})
        return {
            "message": f"Cleared {result.deleted_count} barcode generations",
            "deleted_count": result.deleted_count
        }
        
    except Exception as e:
        logging.error(f"Error clearing barcode history: {str(e)}")
        raise HTTPException(status_code=500, detail={
            "message": "Failed to clear barcode history",
            "error": str(e)
        })

@api_router.get("/templates")
async def get_driver_license_templates():
    """Get sample NY State and Arkansas driver license templates for educational purposes"""
    
    templates = [
        {
            "id": "template1",
            "name": "NY Template",
            "state": "NY",
            "data": {
                "firstName": "FRANK",
                "middleName": "JAMES",
                "lastName": "GRAHAM",
                "dateOfBirth": "1944-05-10",
                "sex": "M",
                "height": "600",
                "eyeColor": "GRN",
                "addressStreet": "537 W 49TH ST APT 14",
                "city": "NEW YORK",
                "state": "NY",
                "postalCode": "10019-0000",
                "licenseNumber": "754714353",
                "issueDate": "2021-03-29",
                "expirationDate": "2025-05-10",
                "restrictions": "NONE",
                "endorsements": "NONE"
            }
        },
        {
            "id": "template2",
            "name": "AR Template",
            "state": "AR",
            "data": {
                "firstName": "BOBBI",
                "middleName": "LEA",
                "lastName": "LOONEY",
                "dateOfBirth": "1992-04-02",
                "sex": "F",
                "height": "063",
                "eyeColor": "BRO",
                "addressStreet": "160 N D ST",
                "city": "CENTERTON",
                "state": "AR",
                "postalCode": "72719-9679",
                "licenseNumber": "927333567",
                "issueDate": "2020-09-22",
                "expirationDate": "2026-04-02",
                "restrictions": "NONE",
                "endorsements": "NONE"
            }
        }
    ]
    
    return {"templates": templates}

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()