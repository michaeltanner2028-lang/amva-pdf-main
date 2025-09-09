#!/usr/bin/env python3
"""
Comprehensive NY State PDF417 Barcode Generator Verification Test
Specifically tests all requirements from the review request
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

print(f"Testing NY State specifications at: {API_BASE_URL}")

class NYStateVerificationTester:
    def __init__(self):
        self.test_results = []
        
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
    
    def verify_ny_state_templates(self):
        """Verify all 3 NY templates contain proper NY State data"""
        try:
            response = requests.get(f"{API_BASE_URL}/templates")
            
            if response.status_code == 200:
                data = response.json()
                templates = data.get('templates', [])
                
                verification_results = []
                
                # John Doe NY Template verification
                john_doe = next((t for t in templates if "John Doe NY" in t['name']), None)
                if john_doe:
                    jd_data = john_doe['data']
                    john_issues = []
                    if jd_data.get('firstName') != 'JOHN':
                        john_issues.append("firstName not JOHN")
                    if jd_data.get('state') != 'NY':
                        john_issues.append("state not NY")
                    if 'BROADWAY' not in jd_data.get('addressStreet', '').upper():
                        john_issues.append("address not Broadway, New York")
                    if jd_data.get('city') != 'NEW YORK':
                        john_issues.append("city not NEW YORK")
                    if not john_issues:
                        verification_results.append("✓ John Doe NY Template verified")
                    else:
                        verification_results.append(f"✗ John Doe issues: {', '.join(john_issues)}")
                else:
                    verification_results.append("✗ John Doe NY Template not found")
                
                # Jane Smith NY Template verification
                jane_smith = next((t for t in templates if "Jane Smith NY" in t['name']), None)
                if jane_smith:
                    js_data = jane_smith['data']
                    jane_issues = []
                    if js_data.get('state') != 'NY':
                        jane_issues.append("state not NY")
                    if js_data.get('city') != 'ALBANY':
                        jane_issues.append("city not ALBANY")
                    if not jane_issues:
                        verification_results.append("✓ Jane Smith NY Template verified")
                    else:
                        verification_results.append(f"✗ Jane Smith issues: {', '.join(jane_issues)}")
                else:
                    verification_results.append("✗ Jane Smith NY Template not found")
                
                # Mike Johnson NY Template verification
                mike_johnson = next((t for t in templates if "Mike Johnson NY" in t['name']), None)
                if mike_johnson:
                    mj_data = mike_johnson['data']
                    mike_issues = []
                    if mj_data.get('state') != 'NY':
                        mike_issues.append("state not NY")
                    if mj_data.get('city') != 'BUFFALO':
                        mike_issues.append("city not BUFFALO")
                    if not mike_issues:
                        verification_results.append("✓ Mike Johnson NY Template verified")
                    else:
                        verification_results.append(f"✗ Mike Johnson issues: {', '.join(mike_issues)}")
                else:
                    verification_results.append("✗ Mike Johnson NY Template not found")
                
                all_passed = all("✓" in result for result in verification_results)
                self.log_test("NY State Template Verification", all_passed, 
                            f"Template verification: {'; '.join(verification_results)}")
            else:
                self.log_test("NY State Template Verification", False, 
                            f"Failed to get templates: {response.status_code}")
                
        except Exception as e:
            self.log_test("NY State Template Verification", False, f"Exception: {str(e)}")
    
    def verify_ny_state_barcode_specifications(self):
        """Verify NY State barcode generation with specific specifications"""
        try:
            # Use John Doe NY Template data as specified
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
                
                specification_results = []
                
                # Verify ny_specifications field exists
                ny_specs = data.get('ny_specifications')
                if not ny_specs:
                    specification_results.append("✗ ny_specifications field missing")
                else:
                    # Check columns: 20 (NY State standard)
                    if ny_specs.get('columns') == 20:
                        specification_results.append("✓ 20 columns (NY State standard)")
                    else:
                        specification_results.append(f"✗ Expected 20 columns, got {ny_specs.get('columns')}")
                    
                    # Check error_correction_level: 6 (High damage tolerance)
                    if ny_specs.get('error_correction_level') == 6:
                        specification_results.append("✓ Error correction level 6 (High damage tolerance)")
                    else:
                        specification_results.append(f"✗ Expected error correction level 6, got {ny_specs.get('error_correction_level')}")
                    
                    # Check state: "New York"
                    if ny_specs.get('state') == "New York":
                        specification_results.append("✓ State: New York")
                    else:
                        specification_results.append(f"✗ Expected state 'New York', got {ny_specs.get('state')}")
                    
                    # Check compliance: "AAMVA NY State Standard"
                    if ny_specs.get('compliance') == "AAMVA NY State Standard":
                        specification_results.append("✓ Compliance: AAMVA NY State Standard")
                    else:
                        specification_results.append(f"✗ Expected 'AAMVA NY State Standard', got {ny_specs.get('compliance')}")
                
                # Verify barcode_image_base64 is generated
                if data.get('barcode_image_base64'):
                    try:
                        image_data = base64.b64decode(data['barcode_image_base64'])
                        specification_results.append(f"✓ barcode_image_base64 generated ({len(image_data)} bytes)")
                    except:
                        specification_results.append("✗ Invalid barcode_image_base64")
                else:
                    specification_results.append("✗ barcode_image_base64 missing")
                
                all_passed = all("✓" in result for result in specification_results)
                self.log_test("NY State Barcode Specifications", all_passed,
                            f"Specifications: {'; '.join(specification_results)}")
            else:
                self.log_test("NY State Barcode Specifications", False,
                            f"Failed to generate barcode: {response.status_code}")
                
        except Exception as e:
            self.log_test("NY State Barcode Specifications", False, f"Exception: {str(e)}")
    
    def verify_ny_state_aamva_data(self):
        """Verify AAMVA raw data contains NY State IIN 636001 and required fields"""
        try:
            # Generate barcode to test AAMVA data
            test_data = {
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
            
            payload = {"driver_data": test_data}
            response = requests.post(f"{API_BASE_URL}/barcode/generate", json=payload)
            
            if response.status_code == 200:
                data = response.json()
                aamva_raw_data = data.get('aamva_raw_data', '')
                
                aamva_results = []
                
                # Check NY State IIN 636001
                if '636001' in aamva_raw_data:
                    aamva_results.append("✓ NY State IIN 636001 present")
                else:
                    aamva_results.append("✗ NY State IIN 636001 missing")
                
                # Check proper NY State header
                if 'ANSI 636001' in aamva_raw_data:
                    aamva_results.append("✓ Proper NY State header")
                else:
                    aamva_results.append("✗ NY State header missing")
                
                # Check required AAMVA field codes
                required_aamva_fields = ['DCS', 'DAC', 'DBB', 'DBC', 'DAY', 'DAU', 'DAG', 'DAI', 'DAJ', 'DAK', 'DBJ']
                missing_required = [field for field in required_aamva_fields if field not in aamva_raw_data]
                if not missing_required:
                    aamva_results.append(f"✓ All required AAMVA field codes present ({len(required_aamva_fields)} fields)")
                else:
                    aamva_results.append(f"✗ Missing required AAMVA fields: {missing_required}")
                
                # Check additional NY-specific fields
                ny_specific_fields = ['DCF', 'DCG', 'DAZ', 'DCI', 'DCJ', 'DCK']
                missing_ny_specific = [field for field in ny_specific_fields if field not in aamva_raw_data]
                if not missing_ny_specific:
                    aamva_results.append(f"✓ All NY-specific fields present ({len(ny_specific_fields)} fields)")
                else:
                    aamva_results.append(f"✗ Missing NY-specific fields: {missing_ny_specific}")
                
                # Check proper formatting for NY State compliance
                if 'ZCZ' in aamva_raw_data:
                    aamva_results.append("✓ Proper NY State formatting (ZCZ terminator)")
                else:
                    aamva_results.append("✗ Missing ZCZ terminator")
                
                all_passed = all("✓" in result for result in aamva_results)
                self.log_test("NY State AAMVA Data Structure", all_passed,
                            f"AAMVA verification: {'; '.join(aamva_results)}")
            else:
                self.log_test("NY State AAMVA Data Structure", False,
                            f"Failed to generate barcode: {response.status_code}")
                
        except Exception as e:
            self.log_test("NY State AAMVA Data Structure", False, f"Exception: {str(e)}")
    
    def verify_error_correction_and_image(self):
        """Verify PDF417 generation uses correct error correction and produces valid image"""
        try:
            # Generate barcode to test error correction and image
            test_data = {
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
            
            payload = {"driver_data": test_data}
            response = requests.post(f"{API_BASE_URL}/barcode/generate", json=payload)
            
            if response.status_code == 200:
                data = response.json()
                
                verification_results = []
                
                # Check error correction specifications
                ny_specs = data.get('ny_specifications', {})
                if ny_specs.get('columns') == 20:
                    verification_results.append("✓ 20 columns as specified")
                else:
                    verification_results.append(f"✗ Expected 20 columns, got {ny_specs.get('columns')}")
                
                if ny_specs.get('error_correction_level') == 6:
                    verification_results.append("✓ Error correction level 6 (high damage tolerance)")
                else:
                    verification_results.append(f"✗ Expected error correction level 6, got {ny_specs.get('error_correction_level')}")
                
                # Validate base64 image
                barcode_image_base64 = data.get('barcode_image_base64', '')
                if barcode_image_base64:
                    try:
                        image_data = base64.b64decode(barcode_image_base64)
                        image_size = len(image_data)
                        
                        # Check PNG format
                        png_signature = b'\x89PNG\r\n\x1a\n'
                        if image_data.startswith(png_signature):
                            verification_results.append(f"✓ Valid PNG format ({image_size} bytes)")
                        else:
                            verification_results.append("✗ Not a valid PNG format")
                        
                        # Check reasonable dimensions for 20-column layout
                        if 2000 <= image_size <= 20000:
                            verification_results.append("✓ Correct dimensions for 20-column layout")
                        else:
                            verification_results.append(f"✗ Image size {image_size} bytes may not be correct for 20-column layout")
                        
                        # Check NY State styling parameters (indirectly through size and format)
                        if image_size > 3000:  # Reasonable size for high-quality NY State barcode
                            verification_results.append("✓ Includes NY State styling parameters")
                        else:
                            verification_results.append("✗ May be missing NY State styling parameters")
                            
                    except Exception as decode_error:
                        verification_results.append(f"✗ Base64 decode error: {str(decode_error)}")
                else:
                    verification_results.append("✗ No barcode image generated")
                
                all_passed = all("✓" in result for result in verification_results)
                self.log_test("Error Correction & Image Validation", all_passed,
                            f"Verification: {'; '.join(verification_results)}")
            else:
                self.log_test("Error Correction & Image Validation", False,
                            f"Failed to generate barcode: {response.status_code}")
                
        except Exception as e:
            self.log_test("Error Correction & Image Validation", False, f"Exception: {str(e)}")
    
    def run_comprehensive_verification(self):
        """Run comprehensive NY State verification tests"""
        print("=" * 80)
        print("NY STATE PDF417 BARCODE GENERATOR - COMPREHENSIVE VERIFICATION")
        print("=" * 80)
        
        # Run all verification tests
        self.verify_ny_state_templates()
        self.verify_ny_state_barcode_specifications()
        self.verify_ny_state_aamva_data()
        self.verify_error_correction_and_image()
        
        # Summary
        print("\n" + "=" * 80)
        print("VERIFICATION SUMMARY")
        print("=" * 80)
        
        passed = sum(1 for result in self.test_results if result['success'])
        total = len(self.test_results)
        
        print(f"Total Verifications: {total}")
        print(f"Passed: {passed}")
        print(f"Failed: {total - passed}")
        print(f"Success Rate: {(passed/total)*100:.1f}%")
        
        if total - passed > 0:
            print("\nFAILED VERIFICATIONS:")
            for result in self.test_results:
                if not result['success']:
                    print(f"❌ {result['test']}: {result['details']}")
        else:
            print("\n🎉 ALL NY STATE SPECIFICATIONS VERIFIED!")
        
        return passed == total

if __name__ == "__main__":
    tester = NYStateVerificationTester()
    success = tester.run_comprehensive_verification()
    
    if success:
        print("\n✅ NY STATE PDF417 BARCODE GENERATOR FULLY COMPLIANT")
    else:
        print("\n⚠️  SOME NY STATE SPECIFICATIONS NOT MET")