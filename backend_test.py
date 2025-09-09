#!/usr/bin/env python3
"""
Comprehensive Backend API Tests for PDF417 Barcode Generator
Tests all API endpoints with various scenarios including validation and error handling
"""

import requests
import json
import base64
import re
from datetime import datetime
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv('/app/frontend/.env')

# Get backend URL from environment
BACKEND_URL = os.getenv('REACT_APP_BACKEND_URL', 'http://localhost:8001')
API_BASE_URL = f"{BACKEND_URL}/api"

print(f"Testing backend at: {API_BASE_URL}")

class PDF417BackendTester:
    def __init__(self):
        self.test_results = []
        self.generated_barcode_id = None
        
    def log_test(self, test_name, success, details=""):
        """Log test results"""
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status}: {test_name}")
        if details:
            print(f"   Details: {details}")
        
        self.test_results.append({
            'test': test_name,
            'success': success,
            'details': details
        })
    
    def test_api_health_check(self):
        """Test 1: Basic API Health Check"""
        try:
            response = requests.get(f"{API_BASE_URL}/")
            
            if response.status_code == 200:
                data = response.json()
                expected_message = "PDF417 Barcode Generator API - Educational Use Only"
                
                if data.get('message') == expected_message:
                    self.log_test("API Health Check", True, f"Response: {data}")
                else:
                    self.log_test("API Health Check", False, f"Unexpected message: {data}")
            else:
                self.log_test("API Health Check", False, f"Status: {response.status_code}")
                
        except Exception as e:
            self.log_test("API Health Check", False, f"Exception: {str(e)}")
    
    def test_ny_state_template_verification(self):
        """Test 2: NY State Template Verification"""
        try:
            response = requests.get(f"{API_BASE_URL}/templates")
            
            if response.status_code == 200:
                data = response.json()
                templates = data.get('templates', [])
                
                # Check if we have 3 NY templates
                if len(templates) == 3:
                    # Check template names for NY State
                    expected_names = ["John Doe NY Template", "Jane Smith NY Template", "Mike Johnson NY Template"]
                    actual_names = [t['name'] for t in templates]
                    
                    ny_template_issues = []
                    
                    # Verify John Doe NY Template
                    john_doe = next((t for t in templates if "John Doe NY" in t['name']), None)
                    if john_doe:
                        data_check = john_doe['data']
                        if data_check.get('firstName') != 'JOHN':
                            ny_template_issues.append("John Doe firstName incorrect")
                        if data_check.get('state') != 'NY':
                            ny_template_issues.append("John Doe state not NY")
                        if 'BROADWAY' not in data_check.get('addressStreet', '').upper():
                            ny_template_issues.append("John Doe address not NY Broadway")
                        if data_check.get('city') != 'NEW YORK':
                            ny_template_issues.append("John Doe city not NEW YORK")
                    else:
                        ny_template_issues.append("John Doe NY Template not found")
                    
                    # Verify Jane Smith NY Template
                    jane_smith = next((t for t in templates if "Jane Smith NY" in t['name']), None)
                    if jane_smith:
                        data_check = jane_smith['data']
                        if data_check.get('state') != 'NY':
                            ny_template_issues.append("Jane Smith state not NY")
                        if data_check.get('city') != 'ALBANY':
                            ny_template_issues.append("Jane Smith city not ALBANY")
                    else:
                        ny_template_issues.append("Jane Smith NY Template not found")
                    
                    # Verify Mike Johnson NY Template
                    mike_johnson = next((t for t in templates if "Mike Johnson NY" in t['name']), None)
                    if mike_johnson:
                        data_check = mike_johnson['data']
                        if data_check.get('state') != 'NY':
                            ny_template_issues.append("Mike Johnson state not NY")
                        if data_check.get('city') != 'BUFFALO':
                            ny_template_issues.append("Mike Johnson city not BUFFALO")
                    else:
                        ny_template_issues.append("Mike Johnson NY Template not found")
                    
                    if not ny_template_issues:
                        self.log_test("NY State Template Verification", True, 
                                    f"All 3 NY templates verified with correct NY State data")
                    else:
                        self.log_test("NY State Template Verification", False, 
                                    f"NY template issues: {', '.join(ny_template_issues)}")
                else:
                    self.log_test("NY State Template Verification", False, f"Expected 3 templates, got {len(templates)}")
            else:
                self.log_test("NY State Template Verification", False, f"Status: {response.status_code}")
                
        except Exception as e:
            self.log_test("NY State Template Verification", False, f"Exception: {str(e)}")
    
    def test_ny_state_barcode_generation(self):
        """Test 3: NY State PDF417 Barcode Generation with NY Specifications"""
        try:
            # Use John Doe NY Template data
            john_doe_ny_data = {
                "firstName": "JOHN",
                "middleName": "MICHAEL",
                "lastName": "DOE",
                "dateOfBirth": "1985-03-15",
                "sex": "M",
                "height": "509",
                "eyeColor": "BRO",
                "addressStreet": "123 BROADWAY",
                "city": "NEW YORK",
                "state": "NY",
                "postalCode": "10001",
                "licenseNumber": "123456789",
                "issueDate": "2020-03-15",
                "expirationDate": "2025-03-15",
                "restrictions": "NONE",
                "endorsements": "NONE"
            }
            
            payload = {"driver_data": john_doe_ny_data}
            response = requests.post(f"{API_BASE_URL}/barcode/generate", json=payload)
            
            if response.status_code == 200:
                data = response.json()
                
                # Check required fields
                required_fields = ['id', 'barcode_image_base64', 'aamva_raw_data', 'created_at', 'driver_data', 'ny_specifications']
                missing_fields = [field for field in required_fields if field not in data]
                
                if not missing_fields:
                    ny_spec_issues = []
                    
                    # Verify NY specifications
                    ny_specs = data.get('ny_specifications', {})
                    if ny_specs.get('columns') != 20:
                        ny_spec_issues.append(f"Expected 20 columns, got {ny_specs.get('columns')}")
                    if ny_specs.get('error_correction_level') != 6:
                        ny_spec_issues.append(f"Expected error correction level 6, got {ny_specs.get('error_correction_level')}")
                    if ny_specs.get('state') != 'New York':
                        ny_spec_issues.append(f"Expected state 'New York', got {ny_specs.get('state')}")
                    if ny_specs.get('compliance') != 'AAMVA NY State Standard':
                        ny_spec_issues.append(f"Expected 'AAMVA NY State Standard', got {ny_specs.get('compliance')}")
                    
                    # Validate base64 image
                    try:
                        base64_data = base64.b64decode(data['barcode_image_base64'])
                        base64_valid = True
                        image_size = len(base64_data)
                    except:
                        base64_valid = False
                        image_size = 0
                    
                    # Check NY State AAMVA data with IIN 636001
                    aamva_data = data['aamva_raw_data']
                    ny_iin_present = '636001' in aamva_data
                    
                    # Check AAMVA field codes
                    required_aamva_fields = ['DCS', 'DAC', 'DBB', 'DBC', 'DAY', 'DAU', 'DAG', 'DAI', 'DAJ', 'DAK', 'DBJ']
                    ny_specific_fields = ['DCF', 'DCG', 'DAZ', 'DCI', 'DCJ', 'DCK']
                    
                    missing_required = [field for field in required_aamva_fields if field not in aamva_data]
                    missing_ny_specific = [field for field in ny_specific_fields if field not in aamva_data]
                    
                    if not ny_spec_issues and base64_valid and ny_iin_present and not missing_required and not missing_ny_specific:
                        self.generated_barcode_id = data['id']  # Store for later tests
                        self.log_test("NY State Barcode Generation", True, 
                                    f"Generated NY State barcode with 20 columns, error correction level 6, IIN 636001, image size {image_size} bytes")
                    else:
                        issues = []
                        if ny_spec_issues:
                            issues.extend(ny_spec_issues)
                        if not base64_valid:
                            issues.append("Invalid base64 image")
                        if not ny_iin_present:
                            issues.append("Missing NY State IIN 636001")
                        if missing_required:
                            issues.append(f"Missing required AAMVA fields: {missing_required}")
                        if missing_ny_specific:
                            issues.append(f"Missing NY-specific fields: {missing_ny_specific}")
                        self.log_test("NY State Barcode Generation", False, f"Issues: {', '.join(issues)}")
                else:
                    self.log_test("NY State Barcode Generation", False, f"Missing fields: {missing_fields}")
            else:
                self.log_test("NY State Barcode Generation", False, 
                            f"Status: {response.status_code}, Response: {response.text}")
                
        except Exception as e:
            self.log_test("NY State Barcode Generation", False, f"Exception: {str(e)}")
    
    def test_ny_state_aamva_data_structure(self):
        """Test 4: NY State AAMVA Data Structure Verification"""
        try:
            # Generate barcode with NY data to test AAMVA structure
            ny_test_data = {
                "firstName": "JOHN",
                "middleName": "MICHAEL", 
                "lastName": "DOE",
                "dateOfBirth": "1985-03-15",
                "sex": "M",
                "height": "509",
                "eyeColor": "BRO",
                "addressStreet": "123 BROADWAY",
                "city": "NEW YORK",
                "state": "NY",
                "postalCode": "10001",
                "licenseNumber": "123456789",
                "issueDate": "2020-03-15",
                "expirationDate": "2025-03-15",
                "restrictions": "NONE",
                "endorsements": "NONE"
            }
            
            payload = {"driver_data": ny_test_data}
            response = requests.post(f"{API_BASE_URL}/barcode/generate", json=payload)
            
            if response.status_code == 200:
                data = response.json()
                aamva_raw_data = data.get('aamva_raw_data', '')
                
                aamva_issues = []
                
                # Check NY State header with IIN 636001
                if 'ANSI 636001' not in aamva_raw_data:
                    aamva_issues.append("Missing NY State header with IIN 636001")
                
                # Check required AAMVA field codes for NY State
                required_fields = {
                    'DCS': 'Last Name',
                    'DAC': 'First Name', 
                    'DAD': 'Middle Name',
                    'DBB': 'Date of Birth',
                    'DBC': 'Sex',
                    'DAY': 'Eye Color',
                    'DAU': 'Height',
                    'DAG': 'Address Street',
                    'DAI': 'City',
                    'DAJ': 'State',
                    'DAK': 'Postal Code',
                    'DBJ': 'License Number',
                    'DBA': 'Expiration Date',
                    'DDE': 'Issue Date'
                }
                
                missing_required = [f"{code} ({desc})" for code, desc in required_fields.items() 
                                  if code not in aamva_raw_data]
                
                # Check additional NY-specific fields
                ny_specific_fields = {
                    'DCF': 'Document Discriminator',
                    'DCG': 'Country',
                    'DAZ': 'Hair Color',
                    'DCI': 'Place of Birth',
                    'DCJ': 'Audit Information',
                    'DCK': 'Inventory Control Number'
                }
                
                missing_ny_specific = [f"{code} ({desc})" for code, desc in ny_specific_fields.items() 
                                     if code not in aamva_raw_data]
                
                # Check proper formatting for NY State compliance
                if 'ZCZ' not in aamva_raw_data:
                    aamva_issues.append("Missing ZCZ terminator")
                
                # Verify data content matches input
                content_issues = []
                if 'DOE' not in aamva_raw_data:
                    content_issues.append("Last name not found")
                if 'JOHN' not in aamva_raw_data:
                    content_issues.append("First name not found")
                if '123456789' not in aamva_raw_data:
                    content_issues.append("License number not found")
                if 'NY' not in aamva_raw_data:
                    content_issues.append("NY state code not found")
                
                if not aamva_issues and not missing_required and not missing_ny_specific and not content_issues:
                    self.log_test("NY State AAMVA Data Structure", True, 
                                f"AAMVA data contains NY State IIN 636001, all required fields, and NY-specific fields")
                else:
                    all_issues = aamva_issues + missing_required + missing_ny_specific + content_issues
                    self.log_test("NY State AAMVA Data Structure", False, 
                                f"AAMVA issues: {', '.join(all_issues[:5])}{'...' if len(all_issues) > 5 else ''}")
            else:
                self.log_test("NY State AAMVA Data Structure", False, 
                            f"Failed to generate barcode: {response.status_code}")
                
        except Exception as e:
            self.log_test("NY State AAMVA Data Structure", False, f"Exception: {str(e)}")
    
    def test_ny_state_base64_image_validation(self):
        """Test 5: NY State Base64 Image Validation"""
        try:
            # Generate barcode to test image validation
            ny_test_data = {
                "firstName": "JOHN",
                "middleName": "MICHAEL",
                "lastName": "DOE", 
                "dateOfBirth": "1985-03-15",
                "sex": "M",
                "height": "509",
                "eyeColor": "BRO",
                "addressStreet": "123 BROADWAY",
                "city": "NEW YORK",
                "state": "NY",
                "postalCode": "10001",
                "licenseNumber": "123456789",
                "issueDate": "2020-03-15",
                "expirationDate": "2025-03-15",
                "restrictions": "NONE",
                "endorsements": "NONE"
            }
            
            payload = {"driver_data": ny_test_data}
            response = requests.post(f"{API_BASE_URL}/barcode/generate", json=payload)
            
            if response.status_code == 200:
                data = response.json()
                barcode_image_base64 = data.get('barcode_image_base64', '')
                ny_specs = data.get('ny_specifications', {})
                
                image_issues = []
                
                # Validate base64 format
                try:
                    image_data = base64.b64decode(barcode_image_base64)
                    image_size = len(image_data)
                    
                    # Check if it's a valid PNG (starts with PNG signature)
                    png_signature = b'\x89PNG\r\n\x1a\n'
                    if not image_data.startswith(png_signature):
                        image_issues.append("Not a valid PNG format")
                    
                    # Check reasonable image size (should be substantial for PDF417)
                    if image_size < 1000:
                        image_issues.append(f"Image too small: {image_size} bytes")
                    elif image_size > 50000:
                        image_issues.append(f"Image too large: {image_size} bytes")
                    
                except Exception as decode_error:
                    image_issues.append(f"Invalid base64 encoding: {str(decode_error)}")
                    image_size = 0
                
                # Verify NY State specifications are reflected in image generation
                spec_issues = []
                if ny_specs.get('columns') != 20:
                    spec_issues.append(f"Expected 20 columns for NY State, got {ny_specs.get('columns')}")
                if ny_specs.get('error_correction_level') != 6:
                    spec_issues.append(f"Expected error correction level 6, got {ny_specs.get('error_correction_level')}")
                
                # Check image dimensions are appropriate for 20-column layout
                # This is indirect validation since we can't easily parse PDF417 structure
                if image_size > 0 and not image_issues:
                    # Reasonable size range for 20-column PDF417 with error correction level 6
                    expected_min_size = 2000
                    expected_max_size = 20000
                    if not (expected_min_size <= image_size <= expected_max_size):
                        image_issues.append(f"Image size {image_size} bytes outside expected range for 20-column PDF417")
                
                if not image_issues and not spec_issues:
                    self.log_test("NY State Base64 Image Validation", True, 
                                f"Valid PNG format, {image_size} bytes, 20-column layout with error correction level 6")
                else:
                    all_issues = image_issues + spec_issues
                    self.log_test("NY State Base64 Image Validation", False, 
                                f"Image issues: {', '.join(all_issues)}")
            else:
                self.log_test("NY State Base64 Image Validation", False, 
                            f"Failed to generate barcode: {response.status_code}")
                
        except Exception as e:
            self.log_test("NY State Base64 Image Validation", False, f"Exception: {str(e)}")
    
    def test_data_validation(self):
        test_cases = [
            {
                "name": "Missing firstName",
                "data": {
                    "lastName": "DOE",
                    "licenseNumber": "D1234567",
                    "dateOfBirth": "1985-03-15",
                    "sex": "M",
                    "state": "CA"
                }
            },
            {
                "name": "Missing lastName", 
                "data": {
                    "firstName": "JOHN",
                    "licenseNumber": "D1234567",
                    "dateOfBirth": "1985-03-15",
                    "sex": "M",
                    "state": "CA"
                }
            },
            {
                "name": "Missing licenseNumber",
                "data": {
                    "firstName": "JOHN",
                    "lastName": "DOE",
                    "dateOfBirth": "1985-03-15",
                    "sex": "M",
                    "state": "CA"
                }
            },
            {
                "name": "Invalid date format",
                "data": {
                    "firstName": "JOHN",
                    "lastName": "DOE",
                    "licenseNumber": "D1234567",
                    "dateOfBirth": "03/15/1985",  # Invalid format
                    "sex": "M",
                    "state": "CA"
                }
            },
            {
                "name": "Invalid sex value",
                "data": {
                    "firstName": "JOHN",
                    "lastName": "DOE",
                    "licenseNumber": "D1234567",
                    "dateOfBirth": "1985-03-15",
                    "sex": "X",  # Invalid value
                    "state": "CA"
                }
            },
            {
                "name": "Invalid state (not 2 characters)",
                "data": {
                    "firstName": "JOHN",
                    "lastName": "DOE",
                    "licenseNumber": "D1234567",
                    "dateOfBirth": "1985-03-15",
                    "sex": "M",
                    "state": "CALIFORNIA"  # Invalid length
                }
            }
        ]
        
        validation_passed = 0
        for test_case in test_cases:
            try:
                payload = {"driver_data": test_case["data"]}
                response = requests.post(f"{API_BASE_URL}/barcode/generate", json=payload)
                
                if response.status_code in [400, 422]:  # FastAPI returns 422 for validation errors
                    validation_passed += 1
                    print(f"   ✅ {test_case['name']}: Correctly rejected ({response.status_code})")
                else:
                    print(f"   ❌ {test_case['name']}: Expected 400/422, got {response.status_code}")
                    
            except Exception as e:
                print(f"   ❌ {test_case['name']}: Exception - {str(e)}")
        
        success = validation_passed == len(test_cases)
        self.log_test("Data Validation", success, 
                     f"Passed {validation_passed}/{len(test_cases)} validation tests")
    
    def test_barcode_history(self):
        """Test 5: Barcode History"""
        try:
            response = requests.get(f"{API_BASE_URL}/barcode/history")
            
            if response.status_code == 200:
                data = response.json()
                
                if isinstance(data, list):
                    if len(data) > 0:
                        # Check first item structure
                        first_item = data[0]
                        required_fields = ['id', 'license_number', 'full_name', 'created_at', 'generation_purpose']
                        missing_fields = [field for field in required_fields if field not in first_item]
                        
                        if not missing_fields:
                            # Check if ordered by most recent first (assuming we have multiple items)
                            if len(data) > 1:
                                first_date = datetime.fromisoformat(data[0]['created_at'].replace('Z', '+00:00'))
                                second_date = datetime.fromisoformat(data[1]['created_at'].replace('Z', '+00:00'))
                                ordered_correctly = first_date >= second_date
                            else:
                                ordered_correctly = True
                            
                            if ordered_correctly:
                                self.log_test("Barcode History", True, 
                                            f"Retrieved {len(data)} history items with correct structure")
                            else:
                                self.log_test("Barcode History", False, "History not ordered by most recent first")
                        else:
                            self.log_test("Barcode History", False, f"Missing fields: {missing_fields}")
                    else:
                        self.log_test("Barcode History", True, "Empty history (valid state)")
                else:
                    self.log_test("Barcode History", False, f"Expected list, got {type(data)}")
            else:
                self.log_test("Barcode History", False, f"Status: {response.status_code}")
                
        except Exception as e:
            self.log_test("Barcode History", False, f"Exception: {str(e)}")
    
    def test_individual_barcode_retrieval(self):
        """Test 6: Individual Barcode Retrieval"""
        # Test with valid ID (if we have one from generation test)
        if self.generated_barcode_id:
            try:
                response = requests.get(f"{API_BASE_URL}/barcode/{self.generated_barcode_id}")
                
                if response.status_code == 200:
                    data = response.json()
                    required_fields = ['id', 'barcode_image_base64', 'aamva_raw_data', 'created_at', 'driver_data']
                    missing_fields = [field for field in required_fields if field not in data]
                    
                    if not missing_fields:
                        self.log_test("Individual Barcode Retrieval (Valid ID)", True, 
                                    f"Retrieved barcode {data['id'][:8]}...")
                    else:
                        self.log_test("Individual Barcode Retrieval (Valid ID)", False, 
                                    f"Missing fields: {missing_fields}")
                else:
                    self.log_test("Individual Barcode Retrieval (Valid ID)", False, 
                                f"Status: {response.status_code}")
                    
            except Exception as e:
                self.log_test("Individual Barcode Retrieval (Valid ID)", False, f"Exception: {str(e)}")
        else:
            self.log_test("Individual Barcode Retrieval (Valid ID)", False, "No barcode ID available from generation test")
        
        # Test with invalid ID
        try:
            invalid_id = "non-existent-id-12345"
            response = requests.get(f"{API_BASE_URL}/barcode/{invalid_id}")
            
            if response.status_code == 404:
                self.log_test("Individual Barcode Retrieval (Invalid ID)", True, "Correctly returned 404")
            else:
                self.log_test("Individual Barcode Retrieval (Invalid ID)", False, 
                            f"Expected 404, got {response.status_code}")
                
        except Exception as e:
            self.log_test("Individual Barcode Retrieval (Invalid ID)", False, f"Exception: {str(e)}")
    
    def test_history_management(self):
        """Test 7: History Management (Clear History)"""
        try:
            response = requests.delete(f"{API_BASE_URL}/barcode/history")
            
            if response.status_code == 200:
                data = response.json()
                
                if 'message' in data and 'deleted_count' in data:
                    self.log_test("History Management", True, 
                                f"Cleared history: {data['message']}")
                else:
                    self.log_test("History Management", False, f"Unexpected response format: {data}")
            else:
                self.log_test("History Management", False, f"Status: {response.status_code}")
                
        except Exception as e:
            self.log_test("History Management", False, f"Exception: {str(e)}")
    
    def test_mongodb_integration(self):
        """Test 8: MongoDB Integration (Verify persistence)"""
        try:
            # Generate a barcode
            test_data = {
                "firstName": "TEST",
                "lastName": "USER",
                "licenseNumber": "T9999999",
                "dateOfBirth": "1990-01-01",
                "sex": "M",
                "height": "600",
                "eyeColor": "BRO",
                "addressStreet": "123 TEST ST",
                "city": "TESTCITY",
                "state": "TX",
                "postalCode": "12345",
                "issueDate": "2020-01-01",
                "expirationDate": "2025-01-01"
            }
            
            payload = {"driver_data": test_data}
            gen_response = requests.post(f"{API_BASE_URL}/barcode/generate", json=payload)
            
            if gen_response.status_code == 200:
                gen_data = gen_response.json()
                barcode_id = gen_data['id']
                
                # Verify it appears in history
                history_response = requests.get(f"{API_BASE_URL}/barcode/history")
                
                if history_response.status_code == 200:
                    history_data = history_response.json()
                    found_in_history = any(item['id'] == barcode_id for item in history_data)
                    
                    if found_in_history:
                        # Verify individual retrieval
                        retrieve_response = requests.get(f"{API_BASE_URL}/barcode/{barcode_id}")
                        
                        if retrieve_response.status_code == 200:
                            self.log_test("MongoDB Integration", True, 
                                        "Data persisted and retrievable from database")
                        else:
                            self.log_test("MongoDB Integration", False, 
                                        "Generated barcode not retrievable individually")
                    else:
                        self.log_test("MongoDB Integration", False, 
                                    "Generated barcode not found in history")
                else:
                    self.log_test("MongoDB Integration", False, 
                                f"History retrieval failed: {history_response.status_code}")
            else:
                self.log_test("MongoDB Integration", False, 
                            f"Barcode generation failed: {gen_response.status_code}")
                
        except Exception as e:
            self.log_test("MongoDB Integration", False, f"Exception: {str(e)}")
    
    def test_ny_barcode_generation_fixed(self):
        """Test FIXED New York PDF417 Barcode Generation with Frank Graham NY template data"""
        try:
            # Use exact Frank Graham NY template data from review request
            frank_graham_ny_data = {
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
            
            payload = {"driver_data": frank_graham_ny_data}
            response = requests.post(f"{API_BASE_URL}/barcode/generate", json=payload)
            
            if response.status_code == 200:
                data = response.json()
                
                # Check required fields
                required_fields = ['id', 'barcode_image_base64', 'aamva_raw_data', 'created_at', 'driver_data', 'state_specifications']
                missing_fields = [field for field in required_fields if field not in data]
                
                if not missing_fields:
                    ny_issues = []
                    
                    # Verify NY state specifications
                    ny_specs = data.get('state_specifications', {})
                    if ny_specs.get('columns') != 20:
                        ny_issues.append(f"Expected 20 columns for NY, got {ny_specs.get('columns')}")
                    if ny_specs.get('error_correction_level') != 6:
                        ny_issues.append(f"Expected error correction level 6, got {ny_specs.get('error_correction_level')}")
                    if ny_specs.get('iin') != '636001':
                        ny_issues.append(f"Expected IIN 636001, got {ny_specs.get('iin')}")
                    if ny_specs.get('compliance') != 'AAMVA NY State Standard (Data Format 11)':
                        ny_issues.append(f"Expected 'AAMVA NY State Standard (Data Format 11)', got {ny_specs.get('compliance')}")
                    
                    # Verify FIXED AAMVA structure for NY
                    aamva_data = data['aamva_raw_data']
                    
                    # Check correct header format for Data Format 11 (not 45)
                    if 'ANSI 636001030002DL00410279ZN00700041DL' not in aamva_data:
                        ny_issues.append("Missing correct NY header for Data Format 11: 'ANSI 636001030002DL00410279ZN00700041DL'")
                    
                    # Check single DCA element (no empty DCA)
                    dca_count = aamva_data.count('DCA')
                    if dca_count != 1:
                        ny_issues.append(f"Should have exactly one DCA element, found {dca_count}")
                    if 'DCAD' not in aamva_data:
                        ny_issues.append("DCA should contain value 'D'")
                    
                    # Check proper field order: DCA, DCB, DCD, DBA, DCS, DCT, DBD, DBB, DBC, DAY, DAU, DAG, DAI, DAJ, DAK, DAQ, DCF, DCG, DDA, DDB, DDD
                    field_order_check = []
                    expected_order = ['DCA', 'DCB', 'DCD', 'DBA', 'DCS', 'DCT', 'DBD', 'DBB', 'DBC', 'DAY', 'DAU', 'DAG', 'DAI', 'DAJ', 'DAK', 'DAQ', 'DCF', 'DCG', 'DDA', 'DDB', 'DDD']
                    
                    # Find positions of each field in the AAMVA data
                    field_positions = {}
                    for field in expected_order:
                        pos = aamva_data.find(field)
                        if pos != -1:
                            field_positions[field] = pos
                        else:
                            field_order_check.append(f"{field} field missing")
                    
                    # Check if fields are in correct order
                    sorted_fields = sorted(field_positions.items(), key=lambda x: x[1])
                    actual_order = [field for field, pos in sorted_fields]
                    
                    for i, expected_field in enumerate(expected_order):
                        if i < len(actual_order) and actual_order[i] != expected_field:
                            field_order_check.append(f"Field order incorrect: expected {expected_field} at position {i+1}, got {actual_order[i] if i < len(actual_order) else 'missing'}")
                            break
                    
                    # Check specific field values for NY
                    field_checks = []
                    if 'DCTFRANK,JAMES' not in aamva_data:
                        field_checks.append("DCT should be 'FRANK,JAMES' (combined names)")
                    if 'DBC1' not in aamva_data:
                        field_checks.append("DBC should be '1' (male)")
                    if 'DAU600' not in aamva_data:
                        field_checks.append("DAU should be '600' (height)")
                    if 'DCFZLTMXV4V02' not in aamva_data:
                        field_checks.append("DCF should be 'ZLTMXV4V02'")
                    if 'DCGUSA' not in aamva_data:
                        field_checks.append("DCG should be 'USA'")
                    if 'DDAF' not in aamva_data:
                        field_checks.append("DDA should be 'F' (compliance type)")
                    if 'DDB09282017' not in aamva_data:
                        field_checks.append("DDB should be '09282017'")
                    if 'DDD0' not in aamva_data:
                        field_checks.append("DDD should be '0'")
                    
                    # Check ZN subfile verification
                    zn_checks = []
                    if 'ZNAGRAHAM@FRANK@JAMES' not in aamva_data:
                        zn_checks.append("ZNA should be 'GRAHAM@FRANK@JAMES'")
                    if 'ZNBQ2[1)mbUD`$54Qt:?,' not in aamva_data:
                        zn_checks.append("ZNB should contain 'Q2[1)mbUD`$54Qt:?,'")
                    if not aamva_data.endswith('ZNZ'):
                        zn_checks.append("Should end with ZNZ terminator")
                    
                    # Validate base64 image
                    try:
                        base64_data = base64.b64decode(data['barcode_image_base64'])
                        base64_valid = True
                        image_size = len(base64_data)
                    except:
                        base64_valid = False
                        image_size = 0
                    
                    all_issues = ny_issues + field_order_check + field_checks + zn_checks
                    if not all_issues and base64_valid:
                        self.generated_barcode_id = data['id']  # Store for later tests
                        self.log_test("NY FIXED Barcode Generation", True, 
                                    f"✅ NY barcode generated with Data Format 11 compliance: 20 columns, error correction level 6, IIN 636001, single DCA element, proper field order, correct field values, ZN subfile verified")
                    else:
                        self.log_test("NY FIXED Barcode Generation", False, 
                                    f"❌ NY AAMVA issues: {', '.join(all_issues[:10])}{'...' if len(all_issues) > 10 else ''}")
                else:
                    self.log_test("NY FIXED Barcode Generation", False, f"Missing fields: {missing_fields}")
            else:
                self.log_test("NY FIXED Barcode Generation", False, 
                            f"Status: {response.status_code}, Response: {response.text}")
                
        except Exception as e:
            self.log_test("NY FIXED Barcode Generation", False, f"Exception: {str(e)}")

    def run_all_tests(self):
        """Run all backend tests focusing on NY PDF417 barcode generation"""
        print("=" * 80)
        print("PDF417 BARCODE GENERATOR - NY FIXED AAMVA COMPLIANCE TESTS")
        print("=" * 80)
        
        # Run tests in order - NY specific tests first
        self.test_api_health_check()
        self.test_ny_barcode_generation_fixed()
        self.test_data_validation()
        self.test_barcode_history()
        self.test_individual_barcode_retrieval()
        self.test_history_management()
        self.test_mongodb_integration()
        
        # Summary
        print("\n" + "=" * 80)
        print("TEST SUMMARY")
        print("=" * 80)
        
        passed = sum(1 for result in self.test_results if result['success'])
        total = len(self.test_results)
        
        print(f"Total Tests: {total}")
        print(f"Passed: {passed}")
        print(f"Failed: {total - passed}")
        print(f"Success Rate: {(passed/total)*100:.1f}%")
        
        if total - passed > 0:
            print("\nFAILED TESTS:")
            for result in self.test_results:
                if not result['success']:
                    print(f"❌ {result['test']}: {result['details']}")
        
        return passed == total

if __name__ == "__main__":
    tester = PDF417BackendTester()
    success = tester.run_all_tests()
    
    if success:
        print("\n🎉 ALL TESTS PASSED!")
    else:
        print("\n⚠️  SOME TESTS FAILED - Check details above")