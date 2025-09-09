from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from datetime import datetime
import uuid

class DriverLicenseData(BaseModel):
    firstName: str
    middleName: Optional[str] = ""
    lastName: str
    dateOfBirth: str
    sex: str
    height: str
    eyeColor: str
    addressStreet: str
    city: str
    state: str
    postalCode: str
    licenseNumber: str
    issueDate: str
    expirationDate: str
    restrictions: Optional[str] = "NONE"
    endorsements: Optional[str] = "NONE"

class BarcodeGeneration(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    driver_data: DriverLicenseData
    aamva_raw_data: str
    barcode_image_base64: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    generation_purpose: str = "educational"

class BarcodeGenerationCreate(BaseModel):
    driver_data: DriverLicenseData

class BarcodeGenerationResponse(BaseModel):
    id: str
    barcode_image_base64: str
    aamva_raw_data: str
    created_at: datetime
    driver_data: DriverLicenseData
    state_specifications: Optional[Dict[str, Any]] = None

class BarcodeHistory(BaseModel):
    id: str
    license_number: str
    full_name: str
    created_at: datetime
    generation_purpose: str