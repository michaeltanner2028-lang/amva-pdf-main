import base64
import io
from datetime import datetime
from pdf417gen import encode, render_image
from PIL import Image
from typing import Dict, Any
from models.barcode import DriverLicenseData

class AAMVADataFormatter:
    """Formats driver license data according to AAMVA standard for educational purposes"""
    
    @staticmethod
    def format_date(date_str: str) -> str:
        """Convert YYYY-MM-DD to MMDDYYYY format"""
        try:
            date_obj = datetime.strptime(date_str, '%Y-%m-%d')
            return date_obj.strftime('%m%d%Y')
        except:
            return date_str.replace('-', '')
    
    @staticmethod
    def generate_aamva_string(data: DriverLicenseData) -> str:
        """Generate AAMVA-compliant data string for different states (NY/AR) educational purposes"""
        
        # Format dates
        dob_formatted = AAMVADataFormatter.format_date(data.dateOfBirth)
        issue_formatted = AAMVADataFormatter.format_date(data.issueDate)
        exp_formatted = AAMVADataFormatter.format_date(data.expirationDate)
        
        # Determine state-specific configuration
        state_code = data.state.upper()
        
        if state_code == "NY":
            # New York State configuration - Fixed to produce Data Format 11 with Jurisdiction Version 03
            header = "@\n\nANSI 636001030002DL00410279ZN00700041DL"
            iin = "636001"
            state_name = "New York"
        elif state_code == "AR":
            # Arkansas State configuration - exact match for original AAMVA structure
            header = "@\n\nANSI 636021090002DL00410251ZA00220036DLDCA"
            iin = "636021"
            state_name = "Arkansas"
        else:
            # Default to NY for other states
            header = "@\n\nANSI 636001070002DL00410275ZC01250232DLDCA"
            iin = "636001"
            state_name = "New York"
        
        # Build AAMVA data fields with state-specific formatting
        if state_code == "AR":
            # Arkansas specific formatting to match exact AAMVA structure
            sex_code = "2" if data.sex.upper() == "F" else "1"  # AR uses 1/2 instead of M/F
            height_formatted = f"063 IN" if data.height == "063" else f"{data.height} IN"
            
            # Arkansas AAMVA header with correct data format
            header = "@\n\nANSI 636021090002DL00410251ZA00220036DLDCA"
            
            aamva_data = f"""{header}
DAQ{data.licenseNumber.upper()}
DCS{data.lastName.upper()}
DDE{'N'}
DAC{data.firstName.upper()}
DDF{'N'}
DAD{data.middleName.upper() if data.middleName else ''}
DDG{'N'}
DCA{'D'}
DCB{data.restrictions or 'NONE'}
DCD{data.endorsements or 'NONE'}
DBD{issue_formatted}
DBB{dob_formatted}
DBA{exp_formatted}
DBC{sex_code}
DAU{height_formatted}
DAY{data.eyeColor.upper()}
DAG{data.addressStreet.upper()}
DAI{data.city.upper()}
DAJ{data.state.upper()}
DAK{data.postalCode.replace('-', '')}
DCF{'22589952 6010'}
DCG{'USA'}
DCK{'0210111993820036'}
DDA{'N'}
DDB{'03012018'}
DDK{'1'}
ZAA{'NONE'}
ZAB{''}
ZAC{''}
ZAD{''}
ZAZ"""
        else:
            # New York and default formatting - Fixed to eliminate duplicate DCA
            # Fix middle name handling for DCT field
            if data.middleName and data.middleName.strip():
                combined_names = f"{data.firstName.upper()},{data.middleName.upper()}"
            else:
                combined_names = data.firstName.upper()
            
            sex_code = "1" if data.sex.upper() == "M" else "2"  # NY uses 1/2 like Arkansas
            height_formatted = data.height  # NY uses raw height number (e.g., 600 for 6'0")
            
            aamva_data = f"""{header}
DCA{'D'}
DCB{data.restrictions or 'NONE'}
DCD{data.endorsements or 'NONE'}
DBA{exp_formatted}
DCS{data.lastName.upper()}
DCT{combined_names}
DBD{issue_formatted}
DBB{dob_formatted}
DBC{sex_code}
DAY{data.eyeColor.upper()}
DAU{height_formatted}
DAG{data.addressStreet.upper()}
DAI{data.city.upper()}
DAJ{data.state.upper()}
DAK{data.postalCode.replace('-', '')}
DAQ{data.licenseNumber.upper()}
DCF{'ZLTMXV4V02'}
DCG{'USA'}
DDA{'F'}
DDB{'09282017'}
DDD{'0'}
ZNA{data.lastName.upper() + '@' + data.firstName.upper() + '@' + (data.middleName.upper() if data.middleName and data.middleName.strip() else '')}
ZNB{'Q2[1)mbUD`$54Qt:?,' + "'6Nq%#_LnIM<pX^r`b@rpp"}
ZNZ"""
        
        return aamva_data

class PDF417BarcodeService:
    """Service for generating PDF417 barcodes for educational purposes"""
    
    @staticmethod
    def generate_barcode(data: DriverLicenseData) -> Dict[str, Any]:
        """Generate PDF417 barcode from driver license data with state-specific specifications"""
        
        try:
            # Generate AAMVA formatted data
            aamva_data = AAMVADataFormatter.generate_aamva_string(data)
            
            # State-specific PDF417 configuration
            state_code = data.state.upper()
            
            if state_code == "AR":
                # Arkansas specifications: Match exact AAMVA structure
                columns = 15
                security_level = 5
                state_name = "Arkansas"
                compliance = "AAMVA AR State Standard (Data Format 11)"
                iin = "636021"
            else:
                # New York State specifications: Force Data Format 11 compatibility
                columns = 20
                security_level = 6
                state_name = "New York"
                compliance = "AAMVA NY State Standard (Data Format 11)" 
                iin = "636001"
            
            # Encode data to PDF417 with specific parameters for AAMVA Data Format 11 compliance
            try:
                # Try compact/text encoding first for Data Format 11
                codes = encode(
                    aamva_data,
                    columns=columns,
                    security_level=security_level,
                    encoding='latin-1'  # Force specific encoding for AAMVA compliance
                )
            except:
                # Fallback to default encoding
                codes = encode(
                    aamva_data,
                    columns=columns,
                    security_level=security_level
                )
            
            # Render as image with state-specific styling
            image = render_image(
                codes, 
                scale=2,              # Appropriate scale for official documents
                ratio=3,              # Height-to-width ratio
                bg_color='white',     # White background
                fg_color='black'      # Black bars
            )
            
            # Convert to base64
            buffer = io.BytesIO()
            image.save(buffer, format='PNG')
            buffer.seek(0)
            image_base64 = base64.b64encode(buffer.getvalue()).decode('utf-8')
            
            # Calculate actual dimensions for verification
            actual_rows = len(codes)
            
            return {
                'success': True,
                'barcode_image_base64': image_base64,
                'aamva_raw_data': aamva_data,
                'image_format': 'PNG',
                'state_specifications': {
                    'columns': columns,
                    'actual_rows': actual_rows,
                    'error_correction_level': security_level,
                    'state': state_name,
                    'state_code': state_code,
                    'iin': iin,
                    'compliance': compliance
                }
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'barcode_image_base64': None,
                'aamva_raw_data': None
            }
    
    @staticmethod
    def validate_driver_data(data: DriverLicenseData) -> Dict[str, Any]:
        """Validate driver license data for educational purposes"""
        
        errors = []
        
        # Basic validation
        if not data.firstName or len(data.firstName.strip()) < 1:
            errors.append("First name is required")
        
        if not data.lastName or len(data.lastName.strip()) < 1:
            errors.append("Last name is required")
            
        if not data.licenseNumber or len(data.licenseNumber.strip()) < 1:
            errors.append("License number is required")
            
        if data.sex not in ['M', 'F']:
            errors.append("Sex must be 'M' or 'F'")
            
        if not data.state or len(data.state) != 2:
            errors.append("State must be 2 characters")
            
        # Date validation
        try:
            datetime.strptime(data.dateOfBirth, '%Y-%m-%d')
        except:
            errors.append("Date of birth must be in YYYY-MM-DD format")
            
        try:
            datetime.strptime(data.issueDate, '%Y-%m-%d')
        except:
            errors.append("Issue date must be in YYYY-MM-DD format")
            
        try:
            datetime.strptime(data.expirationDate, '%Y-%m-%d')
        except:
            errors.append("Expiration date must be in YYYY-MM-DD format")
        
        return {
            'valid': len(errors) == 0,
            'errors': errors
        }