# 🏛️ Multi-State PDF417 Barcode Generator

**Educational Tool for NY & AR State Driver's License Barcode Structure**

An educational web application that generates authentic PDF417 barcodes following official AAMVA standards for New York and Arkansas driver's licenses. This tool demonstrates the structure and encoding of PDF417 barcodes used on real driver's licenses.

## ⚠️ Educational Use Only

This application is designed **exclusively for educational purposes** to demonstrate:
- PDF417 barcode structure and encoding
- AAMVA (American Association of Motor Vehicle Administrators) standards
- State-specific barcode specifications
- Driver's license data formatting

**Do not use this tool to create fraudulent documents.**

---

## 🌟 Features

### **Multi-State Support**
- **🗽 New York State**: 20 columns, Level 6 error correction, IIN 636001
- **🏛️ Arkansas State**: 15 columns, Level 5 error correction, IIN 636021

### **User-Friendly Interface**
- **Date Dropdowns**: Month/Day/Year selectors for date of birth
- **Smart Forms**: Dropdowns for restrictions, endorsements, eye color, etc.
- **Template System**: 4 pre-loaded educational examples
- **Real-Time Generation**: Live PDF417 barcode creation
- **Download Feature**: Save generated barcodes as PNG files

### **Educational Features**
- **AAMVA Field Codes**: Complete explanation of all field codes
- **Raw Data Display**: Shows encoded barcode data structure
- **State Specifications**: Detailed specs for each supported state
- **Generation History**: Track recent barcode generations

---

## 🛠️ Prerequisites

Before you begin, ensure you have the following installed on your system:

### **Required Software:**
1. **Node.js** (version 16 or higher)
   - Download from: https://nodejs.org/
   - Check version: `node --version`

2. **Python** (version 3.8 or higher)
   - Download from: https://python.org/
   - Check version: `python --version` or `python3 --version`

3. **MongoDB** (Community Edition)
   - Download from: https://www.mongodb.com/try/download/community
   - Or use MongoDB Atlas (cloud version)

4. **Yarn Package Manager**
   - Install with: `npm install -g yarn`
   - Check version: `yarn --version`

### **System Requirements:**
- **Operating System**: Windows 10+, macOS 10.14+, or Linux
- **RAM**: 4GB minimum, 8GB recommended
- **Storage**: 2GB free space
- **Internet**: Required for initial setup and dependencies

---

## 📥 Installation Guide

### **Step 1: Download/Clone the Project**

If you have Git installed:
```bash
git clone <repository-url>
cd pdf417-barcode-generator
```

Or download as ZIP file and extract to your desired folder.

### **Step 2: Set Up the Backend**

1. **Navigate to backend directory:**
   ```bash
   cd backend
   ```

2. **Create Python virtual environment (recommended):**
   ```bash
   # On Windows
   python -m venv venv
   venv\Scripts\activate

   # On macOS/Linux
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Install Python dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables:**
   - Create a `.env` file in the `backend` directory
   - Add the following content:
   ```env
   MONGO_URL=mongodb://localhost:27017
   DB_NAME=pdf417_generator
   ```

### **Step 3: Set Up the Frontend**

1. **Navigate to frontend directory:**
   ```bash
   cd ../frontend
   ```

2. **Install Node.js dependencies:**
   ```bash
   yarn install
   ```

3. **Set up environment variables:**
   - The frontend `.env` file should already exist
   - Verify it contains:
   ```env
   REACT_APP_BACKEND_URL=http://localhost:8001
   ```

### **Step 4: Set Up MongoDB**

**Option A: Local MongoDB**
1. Start MongoDB service:
   ```bash
   # On Windows (if installed as service)
   net start MongoDB

   # On macOS (with Homebrew)
   brew services start mongodb-community

   # On Linux
   sudo systemctl start mongod
   ```

**Option B: MongoDB Atlas (Cloud)**
1. Create account at https://www.mongodb.com/atlas
2. Create a free cluster
3. Get connection string
4. Update `MONGO_URL` in backend `.env` file

---

## 🚀 Running the Application

### **Method 1: Using Supervisorctl (Recommended)**

If supervisorctl is available on your system:

1. **Start all services:**
   ```bash
   sudo supervisorctl start all
   ```

2. **Check status:**
   ```bash
   sudo supervisorctl status
   ```

3. **View logs:**
   ```bash
   tail -f /var/log/supervisor/backend.*.log
   tail -f /var/log/supervisor/frontend.*.log
   ```

### **Method 2: Manual Start (Alternative)**

**Terminal 1 - Backend:**
```bash
cd backend
source venv/bin/activate  # On Windows: venv\Scripts\activate
python -m uvicorn server:app --host 0.0.0.0 --port 8001 --reload
```

**Terminal 2 - Frontend:**
```bash
cd frontend
yarn start
```

**Terminal 3 - MongoDB (if not running as service):**
```bash
mongod --dbpath /path/to/your/db/directory
```

### **Verification**

1. **Backend**: Visit http://localhost:8001/api/
   - Should see: `{"message": "PDF417 Barcode Generator API - Educational Use Only"}`

2. **Frontend**: Visit http://localhost:3000
   - Should see the Multi-State PDF417 Barcode Generator interface

---

## 📖 How to Use the Application

### **Step 1: Open the Application**
- Navigate to http://localhost:3000 in your web browser
- You should see the Multi-State PDF417 Barcode Generator interface

### **Step 2: Choose a Template (Optional)**
- Click the "Load Template" dropdown
- Select from 4 educational templates:
  - John Doe NY Template
  - Jane Smith NY Template  
  - Bobbi Looney AR Template
  - Mike Johnson AR Template

### **Step 3: Enter Driver Information**

**Personal Information:**
- Enter First Name, Last Name, Middle Name
- Select Date of Birth using Month/Day/Year dropdowns
- Choose Sex (Male/Female)
- Enter Height (e.g., "509" for 5'9")
- Select Eye Color from dropdown

**Address Information:**
- Enter Street Address
- Enter City name
- Select State (New York or Arkansas)
- Enter ZIP Code

**License Information:**
- Enter License Number
- Select Issue Date and Expiration Date
- Choose Restrictions (if any)
- Choose Endorsements (if any)

### **Step 4: Generate Barcode**
- Click "Generate PDF417 Barcode" button
- Wait for the barcode to generate (usually 2-5 seconds)
- The barcode will appear on the right side

### **Step 5: View Results**
- **Generated Barcode**: Visual PDF417 barcode image
- **State Specifications**: Shows columns, error correction level, IIN
- **AAMVA Raw Data**: Complete encoded data structure
- **Field Codes Explanation**: Detailed breakdown of all fields

### **Step 6: Download (Optional)**
- Click "Download [State] Barcode" button
- Save the PNG file to your computer

---

## 🔧 Troubleshooting

### **Common Issues and Solutions**

**1. Backend won't start**
- Check if MongoDB is running
- Verify Python dependencies are installed
- Check if port 8001 is available
- Look at backend logs for specific errors

**2. Frontend won't start**
- Verify Node.js and Yarn are installed
- Check if port 3000 is available
- Clear node_modules and reinstall: `rm -rf node_modules && yarn install`

**3. Barcode generation fails**
- Check browser console for errors
- Verify backend is accessible at http://localhost:8001/api/
- Ensure all required fields are filled correctly

**4. MongoDB connection issues**
- Verify MongoDB service is running
- Check connection string in backend/.env
- Test MongoDB connection manually

**5. Template loading fails**
- Check network tab in browser developer tools
- Verify backend API endpoints are accessible
- Check for CORS issues in browser console

### **Getting Help**

**Debug Steps:**
1. Check browser console (F12 → Console tab)
2. Check backend logs in terminal or log files
3. Verify all services are running
4. Test API endpoints manually

**Log Locations:**
- Backend logs: `/var/log/supervisor/backend.*.log`
- Frontend logs: Browser console
- MongoDB logs: Usually in `/var/log/mongodb/`

---

## 📁 Project Structure

```
pdf417-barcode-generator/
├── backend/                    # Python FastAPI backend
│   ├── models/                # Pydantic data models
│   │   └── barcode.py        # Barcode data structures
│   ├── services/             # Business logic
│   │   └── barcode_service.py # PDF417 generation service
│   ├── server.py             # Main FastAPI application
│   ├── requirements.txt      # Python dependencies
│   └── .env                  # Backend environment variables
│
├── frontend/                  # React frontend application
│   ├── src/
│   │   ├── components/       # React components
│   │   │   ├── ui/          # Reusable UI components
│   │   │   └── BarcodeGenerator.jsx # Main component
│   │   ├── hooks/           # Custom React hooks
│   │   ├── utils/           # Utility functions
│   │   ├── App.js           # Main App component
│   │   └── index.js         # Entry point
│   ├── package.json         # Node.js dependencies
│   ├── tailwind.config.js   # Tailwind CSS configuration
│   └── .env                 # Frontend environment variables
│
├── README.md                # This file
└── test_result.md          # Testing documentation
```

---

## 🎓 Educational Information

### **AAMVA Standards**
This application demonstrates the American Association of Motor Vehicle Administrators (AAMVA) standards used in real driver's licenses:

**Field Codes Explained:**
- **DCS**: Customer Family Name (Last Name)
- **DAC**: Driver First Name  
- **DAD**: Driver Middle Name or Initial
- **DBB**: Date of Birth (MMDDYYYY format)
- **DBC**: Physical Description - Sex
- **DAY**: Physical Description - Eye Color
- **DAU**: Physical Description - Height
- **DAG**: Address - Street 1
- **DAI**: Address - City
- **DAJ**: Address - Jurisdiction Code (State)
- **DAK**: Address - Postal Code
- **DAQ**: Customer ID Number (License Number)
- **DBA**: Document Expiration Date
- **DBD**: Document Issue Date

### **State Differences**
**New York (IIN: 636001):**
- 20 columns for barcode structure
- Level 6 error correction (very high damage tolerance)
- Standard AAMVA field formatting
- Sex encoded as M/F

**Arkansas (IIN: 636021):**
- 15 columns for barcode structure  
- Level 5 error correction (high damage tolerance)
- Additional Arkansas-specific fields
- Sex encoded as 1 (Male) / 2 (Female)
- Height in inches format

---

## 🔒 Security and Legal Notes

### **Educational Purpose Only**
- This tool is designed for educational and demonstration purposes
- Generated barcodes contain fictional data for learning
- Do not attempt to use generated barcodes for fraudulent purposes
- This application does not store or transmit real personal information

### **Data Privacy**
- All data processing occurs locally or on your specified servers
- No personal information is sent to external services
- Generated barcodes are stored temporarily for educational purposes
- Clear browser data to remove any locally stored information

### **Legal Compliance**
- Comply with all local and federal laws regarding document security
- Use only for educational, research, or legitimate business purposes
- Respect intellectual property rights of AAMVA standards
- Report any misuse or security concerns immediately

---

## 🤝 Contributing

This is an educational project. If you'd like to contribute:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

### **Development Guidelines**
- Follow existing code style and structure
- Add comments for complex logic
- Update README for new features
- Test both NY and AR state functionality
- Maintain educational purpose and appropriate disclaimers

---

## 📄 License

This project is created for educational purposes. Please respect:
- AAMVA standards and intellectual property
- State motor vehicle department regulations
- Federal and local laws regarding document security
- Ethical use guidelines for educational tools

---

## 📞 Support

For technical support or questions:
1. Check the troubleshooting section above
2. Review project documentation
3. Examine browser console and backend logs
4. Test with default template data first

Remember: This is an educational tool for learning about PDF417 barcode structure and AAMVA standards. Always use responsibly and in compliance with applicable laws.

---

**Built with ❤️ for educational purposes**
- **Frontend**: React, TailwindCSS, Axios
- **Backend**: Python, FastAPI, MongoDB
- **Barcode Generation**: pdf417gen library
- **Standards**: AAMVA Driver License/ID Card Design Standard
