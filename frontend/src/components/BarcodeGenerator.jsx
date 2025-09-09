import React, { useState, useRef, useEffect } from 'react';
import axios from 'axios';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from './ui/card';
import { Button } from './ui/button';
import { Input } from './ui/input';
import { Label } from './ui/label';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from './ui/select';
import { Textarea } from './ui/textarea';
import { Badge } from './ui/badge';
import { AlertCircle, Download, History, Loader2 } from 'lucide-react';
import { Alert, AlertDescription } from './ui/alert';
import { useToast } from '../hooks/use-toast';

// Suppress ResizeObserver errors (non-critical)
const originalError = console.error;
console.error = (...args) => {
  if (args[0] && args[0].includes('ResizeObserver loop')) {
    return;
  }
  originalError.apply(console, args);
};

// Error Boundary Component
class ErrorBoundary extends React.Component {
  constructor(props) {
    super(props);
    this.state = { hasError: false };
  }

  static getDerivedStateFromError(error) {
    return { hasError: true };
  }

  componentDidCatch(error, errorInfo) {
    // Ignore ResizeObserver errors
    if (error.message && error.message.includes('ResizeObserver')) {
      this.setState({ hasError: false });
      return;
    }
    console.error('Component error:', error, errorInfo);
  }

  render() {
    if (this.state.hasError) {
      return (
        <div className="p-4 bg-red-50 border border-red-200 rounded-lg">
          <h3 className="text-red-800 font-semibold">Something went wrong</h3>
          <p className="text-red-600 text-sm">Please refresh the page and try again.</p>
        </div>
      );
    }

    return this.props.children;
  }
}

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const BarcodeGenerator = () => {
  const { toast } = useToast();
  const [formData, setFormData] = useState({
    firstName: 'FRANK',
    middleName: 'JAMES',
    lastName: 'GRAHAM',
    dateOfBirth: '1944-05-10',
    sex: 'M',
    height: '600',
    eyeColor: 'GRN',
    addressStreet: '537 W 49TH ST APT 14',
    city: 'NEW YORK',
    state: 'NY',
    postalCode: '10019-0000',
    licenseNumber: '754714353',
    issueDate: '2021-03-29',
    expirationDate: '2025-05-10',
    restrictions: 'NONE',
    endorsements: 'NONE'
  });

  const [currentState, setCurrentState] = useState('NY');
  const [stateSpecs, setStateSpecs] = useState(null);

  const [templates, setTemplates] = useState([]);
  const [selectedTemplate, setSelectedTemplate] = useState('template1');
  const [rawData, setRawData] = useState('');
  const [barcodeImage, setBarcodeImage] = useState('');
  const [isGenerating, setIsGenerating] = useState(false);
  const [history, setHistory] = useState([]);
  const [showHistory, setShowHistory] = useState(false);
  const [errors, setErrors] = useState([]);

  // Load templates on component mount
  useEffect(() => {
    loadTemplates();
    loadHistory();
  }, []);

  const loadTemplates = async () => {
    try {
      console.log('Loading templates from:', `${API}/templates`);
      const response = await axios.get(`${API}/templates`);
      console.log('Templates loaded:', response.data);
      setTemplates(response.data.templates);
    } catch (error) {
      console.error('Error loading templates:', error);
      console.error('Template loading error response:', error.response?.data);
    }
  };

  const loadHistory = async () => {
    try {
      const response = await axios.get(`${API}/barcode/history?limit=10`);
      setHistory(response.data);
    } catch (error) {
      console.error('Error loading history:', error);
    }
  };

  const handleInputChange = (field, value) => {
    setFormData(prev => ({
      ...prev,
      [field]: value
    }));
    
    // Update current state when state field changes
    if (field === 'state') {
      setCurrentState(value);
    }
    
    setErrors([]); // Clear errors when user modifies data
  };

  const handleDateChange = (field, dateField, value) => {
    // Add debouncing to prevent rapid state changes
    setTimeout(() => {
      const currentDate = formData[field] || '2021-01-01';
      const dateComponents = currentDate.split('-');
      let year = dateComponents[0] || '2021';
      let month = dateComponents[1] || '01';
      let day = dateComponents[2] || '01';

      if (dateField === 'year') year = value;
      if (dateField === 'month') month = value.padStart(2, '0');
      if (dateField === 'day') day = value.padStart(2, '0');

      const newDate = `${year}-${month}-${day}`;
      setFormData(prev => ({
        ...prev,
        [field]: newDate
      }));
      setErrors([]);
    }, 0);
  };

  // Helper function to get date components for any date field
  const getDateComponents = (dateString) => {
    try {
      if (!dateString || typeof dateString !== 'string') {
        return { year: '2021', month: '01', day: '01' };
      }
      const parts = dateString.split('-');
      if (parts.length !== 3) {
        return { year: '2021', month: '01', day: '01' };
      }
      return {
        year: parts[0] || '2021',
        month: parts[1] || '01',
        day: parts[2] || '01'
      };
    } catch (error) {
      console.warn('Date parsing error:', error);
      return { year: '2021', month: '01', day: '01' };
    }
  };

  // Reusable date dropdown component with error boundary
  const DateDropdowns = React.memo(({ label, field, dateValue, yearRange = [1930, 2030] }) => {
    const dateComps = React.useMemo(() => getDateComponents(dateValue), [dateValue]);
    
    return (
      <div className="input-group">
        <Label className="text-sm font-medium text-gray-700 mb-3 block">
          {label}
        </Label>
        <div className="dob-container">
          <div className="grid grid-cols-3 gap-3">
            <div className="dob-dropdown">
              <Label className="dob-label">Month</Label>
              <Select 
                key={`${field}-month-${dateComps.month}`}
                value={dateComps.month} 
                onValueChange={(value) => handleDateChange(field, 'month', value)}
              >
                <SelectTrigger className="bg-white border-blue-200 hover:border-blue-300">
                  <SelectValue placeholder="Month" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="01">January</SelectItem>
                  <SelectItem value="02">February</SelectItem>
                  <SelectItem value="03">March</SelectItem>
                  <SelectItem value="04">April</SelectItem>
                  <SelectItem value="05">May</SelectItem>
                  <SelectItem value="06">June</SelectItem>
                  <SelectItem value="07">July</SelectItem>
                  <SelectItem value="08">August</SelectItem>
                  <SelectItem value="09">September</SelectItem>
                  <SelectItem value="10">October</SelectItem>
                  <SelectItem value="11">November</SelectItem>
                  <SelectItem value="12">December</SelectItem>
                </SelectContent>
              </Select>
            </div>
            
            <div className="dob-dropdown">
              <Label className="dob-label">Day</Label>
              <Select 
                key={`${field}-day-${dateComps.day}`}
                value={dateComps.day} 
                onValueChange={(value) => handleDateChange(field, 'day', value)}
              >
                <SelectTrigger className="bg-white border-blue-200 hover:border-blue-300">
                  <SelectValue placeholder="Day" />
                </SelectTrigger>
                <SelectContent>
                  {Array.from({length: 31}, (_, i) => i + 1).map(day => (
                    <SelectItem key={day} value={day.toString().padStart(2, '0')}>
                      {day}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>
            
            <div className="dob-dropdown">
              <Label className="dob-label">Year</Label>
              <Select 
                key={`${field}-year-${dateComps.year}`}
                value={dateComps.year} 
                onValueChange={(value) => handleDateChange(field, 'year', value)}
              >
                <SelectTrigger className="bg-white border-blue-200 hover:border-blue-300">
                  <SelectValue placeholder="Year" />
                </SelectTrigger>
                <SelectContent>
                  {Array.from({length: yearRange[1] - yearRange[0] + 1}, (_, i) => yearRange[1] - i).map(year => (
                    <SelectItem key={year} value={year.toString()}>
                      {year}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>
          </div>
        </div>
      </div>
    );
  });

  const loadTemplate = (templateId) => {
    const template = templates.find(t => t.id === templateId);
    if (template) {
      setFormData(template.data);
      setSelectedTemplate(templateId);
      setCurrentState(template.data.state);
      setBarcodeImage('');
      setRawData('');
      setStateSpecs(null);
      setErrors([]);
    }
  };

  const generateBarcode = async () => {
    setIsGenerating(true);
    setErrors([]);

    try {
      console.log('Generating barcode with data:', formData);
      
      // Format dates to ensure compatibility
      const formattedData = {
        ...formData,
        issueDate: formData.issueDate || '2020-03-15',
        expirationDate: formData.expirationDate || '2025-03-15',
        addressStreet: formData.addressStreet || '123 MAIN ST',
        city: formData.city || 'ANYTOWN',
        postalCode: formData.postalCode || '90210'
      };

      const response = await axios.post(`${API}/barcode/generate`, {
        driver_data: formattedData
      });

      console.log('Barcode generation response:', response.data);
      
      const result = response.data;
      setBarcodeImage(result.barcode_image_base64);
      setRawData(result.aamva_raw_data);
      setStateSpecs(result.state_specifications);
      
      // Refresh history
      await loadHistory();

      // Show success message without toast for now
      console.log('PDF417 barcode generated successfully!');

    } catch (error) {
      console.error('Error generating barcode:', error);
      console.error('Error response:', error.response?.data);
      
      if (error.response?.data?.detail?.errors) {
        setErrors(error.response.data.detail.errors);
      } else {
        const errorMessage = error.response?.data?.detail?.message || 'Failed to generate barcode';
        setErrors([errorMessage]);
      }
    } finally {
      setIsGenerating(false);
    }
  };

  const downloadBarcode = () => {
    if (!barcodeImage) return;
    
    const link = document.createElement('a');
    link.download = `driver-license-barcode-${formData.licenseNumber}.png`;
    link.href = `data:image/png;base64,${barcodeImage}`;
    link.click();
  };

  const clearHistory = async () => {
    try {
      await axios.delete(`${API}/barcode/history`);
      setHistory([]);
      toast({
        title: "Success",
        description: "Barcode history cleared",
        variant: "default"
      });
    } catch (error) {
      console.error('Error clearing history:', error);
      toast({
        title: "Error",
        description: "Failed to clear history",
        variant: "destructive"
      });
    }
  };

  return (
    <div className="container mx-auto px-4 py-8">
      <div className="text-center mb-8">
        <h1 className="text-4xl font-bold text-gray-900 mb-4">
          Multi-State PDF417 Barcode Generator
        </h1>
        <p className="text-lg text-gray-600 mb-4">
          Educational Tool for NY & AR State Driver's License Barcode Structure
        </p>
        <div className="flex justify-center space-x-4 mb-4">
          <Badge variant="outline" className="bg-blue-50 text-blue-800 border-blue-200">
            🏛️ New York (20 Columns)
          </Badge>
          <Badge variant="outline" className="bg-red-50 text-red-800 border-red-200">
            🏛️ Arkansas (15 Columns)
          </Badge>
          <Badge variant="outline" className="bg-yellow-50 text-yellow-800 border-yellow-200 educational-badge">
            🎓 Educational Use Only
          </Badge>
          <Badge variant="outline" className="bg-green-50 text-green-800 border-green-200">
            🛡️ High Error Correction
          </Badge>
        </div>
      </div>

      {errors.length > 0 && (
        <Alert variant="destructive" className="mb-6">
          <AlertCircle className="h-4 w-4" />
          <AlertDescription>
            <div className="font-semibold mb-2">Please fix the following errors:</div>
            <ul className="list-disc list-inside space-y-1">
              {errors.map((error, index) => (
                <li key={index}>{error}</li>
              ))}
            </ul>
          </AlertDescription>
        </Alert>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        {/* Form Section */}
        <Card className="h-fit form-section">
          <CardHeader>
            <CardTitle>Multi-State Driver's License Information</CardTitle>
            <CardDescription>
              Enter or modify driver's license data for educational barcode generation (NY: 20 cols, AR: 15 cols)
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            {/* Template Selector */}
            <div>
              <Label htmlFor="template">Load Template</Label>
              <Select value={selectedTemplate} onValueChange={loadTemplate}>
                <SelectTrigger>
                  <SelectValue placeholder="Select a template" />
                </SelectTrigger>
                <SelectContent>
                  {templates.map(template => (
                    <SelectItem key={template.id} value={template.id}>
                      {template.name}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>

            {/* Personal Information */}
            <div className="field-grid grid-cols-2 gap-4">
              <div className="input-group">
                <Label htmlFor="firstName">First Name</Label>
                <Input
                  id="firstName"
                  value={formData.firstName}
                  onChange={(e) => handleInputChange('firstName', e.target.value)}
                />
              </div>
              <div className="input-group">
                <Label htmlFor="lastName">Last Name</Label>
                <Input
                  id="lastName"
                  value={formData.lastName}
                  onChange={(e) => handleInputChange('lastName', e.target.value)}
                />
              </div>
            </div>

            <div className="input-group">
              <Label htmlFor="middleName">Middle Name</Label>
              <Input
                id="middleName"
                value={formData.middleName}
                onChange={(e) => handleInputChange('middleName', e.target.value)}
              />
            </div>

            <div className="field-grid grid-cols-2 gap-4">
              <ErrorBoundary>
                <DateDropdowns 
                  label="Date of Birth" 
                  field="dateOfBirth" 
                  dateValue={formData.dateOfBirth}
                  yearRange={[1930, 2010]}
                />
              </ErrorBoundary>
              <div className="input-group">
                <Label htmlFor="sex">Sex</Label>
                <Select value={formData.sex} onValueChange={(value) => handleInputChange('sex', value)}>
                  <SelectTrigger>
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="M">Male</SelectItem>
                    <SelectItem value="F">Female</SelectItem>
                  </SelectContent>
                </Select>
              </div>
            </div>

            <div className="field-grid grid-cols-2 gap-4">
              <div className="input-group">
                <Label htmlFor="height">Height</Label>
                <Input
                  id="height"
                  value={formData.height}
                  onChange={(e) => handleInputChange('height', e.target.value)}
                  placeholder="e.g., 509 (5'9'')"
                />
              </div>
              <div className="input-group">
                <Label htmlFor="eyeColor">Eye Color</Label>
                <Select value={formData.eyeColor} onValueChange={(value) => handleInputChange('eyeColor', value)}>
                  <SelectTrigger>
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="BLU">Blue</SelectItem>
                    <SelectItem value="BRO">Brown</SelectItem>
                    <SelectItem value="GRN">Green</SelectItem>
                    <SelectItem value="HAZ">Hazel</SelectItem>
                    <SelectItem value="GRY">Gray</SelectItem>
                  </SelectContent>
                </Select>
              </div>
            </div>

            {/* Address */}
            <div className="input-group">
              <Label htmlFor="addressStreet">Street Address</Label>
              <Input
                id="addressStreet"
                value={formData.addressStreet}
                onChange={(e) => handleInputChange('addressStreet', e.target.value)}
              />
            </div>

            <div className="field-grid grid-cols-3 gap-4">
              <div className="input-group">
                <Label htmlFor="city">City</Label>
                <Input
                  id="city"
                  value={formData.city}
                  onChange={(e) => handleInputChange('city', e.target.value)}
                />
              </div>
              <div className="input-group">
                <Label htmlFor="state">State</Label>
                <Select value={formData.state} onValueChange={(value) => handleInputChange('state', value)}>
                  <SelectTrigger className={formData.state === 'NY' ? 'bg-blue-50' : 'bg-red-50'}>
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="NY">New York (NY)</SelectItem>
                    <SelectItem value="AR">Arkansas (AR)</SelectItem>
                  </SelectContent>
                </Select>
              </div>
              <div className="input-group">
                <Label htmlFor="postalCode">ZIP Code</Label>
                <Input
                  id="postalCode"
                  value={formData.postalCode}
                  onChange={(e) => handleInputChange('postalCode', e.target.value)}
                />
              </div>
            </div>

            {/* License Information */}
            <div className="field-grid grid-cols-2 gap-4">
              <div className="input-group">
                <Label htmlFor="licenseNumber">{currentState} License Number</Label>
                <Input
                  id="licenseNumber"
                  value={formData.licenseNumber}
                  onChange={(e) => handleInputChange('licenseNumber', e.target.value)}
                  placeholder={currentState === 'NY' ? '754714353' : '927333567'}
                  className={currentState === 'NY' ? 'bg-blue-50' : 'bg-red-50'}
                />
              </div>
              <ErrorBoundary>
                <DateDropdowns 
                  label="Issue Date" 
                  field="issueDate" 
                  dateValue={formData.issueDate}
                  yearRange={[2015, 2025]}
                />
              </ErrorBoundary>
            </div>

            <ErrorBoundary>
              <DateDropdowns 
                label="Expiration Date" 
                field="expirationDate" 
                dateValue={formData.expirationDate}
                yearRange={[2023, 2035]}
              />
            </ErrorBoundary>

            <div className="field-grid grid-cols-2 gap-4">
              <div className="input-group">
                <Label htmlFor="restrictions">Restrictions</Label>
                <Select value={formData.restrictions || 'NONE'} onValueChange={(value) => handleInputChange('restrictions', value)}>
                  <SelectTrigger>
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="NONE">None</SelectItem>
                    <SelectItem value="A">Corrective Lenses</SelectItem>
                    <SelectItem value="B">Outside Mirror</SelectItem>
                    <SelectItem value="C">Daylight Only</SelectItem>
                    <SelectItem value="D">Limited Speed</SelectItem>
                    <SelectItem value="E">No Manual Transmission</SelectItem>
                  </SelectContent>
                </Select>
              </div>
              <div className="input-group">
                <Label htmlFor="endorsements">Endorsements</Label>
                <Select value={formData.endorsements || 'NONE'} onValueChange={(value) => handleInputChange('endorsements', value)}>
                  <SelectTrigger>
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="NONE">None</SelectItem>
                    <SelectItem value="M">Motorcycle</SelectItem>
                    <SelectItem value="H">Hazmat</SelectItem>
                    <SelectItem value="P">Passenger</SelectItem>
                    <SelectItem value="S">School Bus</SelectItem>
                    <SelectItem value="N">Tank Vehicle</SelectItem>
                  </SelectContent>
                </Select>
              </div>
            </div>

            {/* Auto-Generated Fields Info */}
            <div className="mt-6 p-4 bg-gray-50 rounded-lg border">
              <h4 className="font-semibold text-gray-900 mb-2">🤖 Auto-Generated Fields:</h4>
              <div className="grid grid-cols-2 gap-2 text-sm text-gray-600">
                <div>• Document Discriminator (DCF)</div>
                <div>• Inventory Control (DCK)</div>
                <div>• Name Truncation Flags</div>
                <div>• Vehicle Class (D - Standard)</div>
                <div>• Country Code (USA)</div>
                <div>• Compliance Type (N)</div>
                <div>• Card Revision Date</div>
                <div>• Organ Donor Status</div>
              </div>
            </div>

            <Button 
              onClick={generateBarcode} 
              className="w-full generate-button" 
              size="lg"
              disabled={isGenerating}
            >
              {isGenerating ? (
                <>
                  <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                  Generating...
                </>
              ) : (
                'Generate PDF417 Barcode'
              )}
            </Button>
          </CardContent>
        </Card>

        {/* Barcode and Data Section */}
        <div className="space-y-6">
          {/* Generated Barcode */}
          <Card className="barcode-section">
            <CardHeader>
              <CardTitle>Generated {currentState} State PDF417 Barcode</CardTitle>
              <CardDescription>
                Real PDF417 barcode with {currentState === 'NY' ? 'New York (20 columns, Level 6)' : 'Arkansas (15 columns, Level 5)'} specifications
              </CardDescription>
            </CardHeader>
            <CardContent>
              <div className="barcode-canvas-container text-center">
                {barcodeImage ? (
                  <div>
                    {stateSpecs && (
                      <div className={`mb-4 p-3 rounded-lg border ${currentState === 'NY' ? 'bg-blue-50 border-blue-200' : 'bg-red-50 border-red-200'}`}>
                        <div className="grid grid-cols-2 gap-4 text-sm">
                          <div><strong>Columns:</strong> {stateSpecs.columns} ({stateSpecs.state} Standard)</div>
                          <div><strong>Error Correction:</strong> Level {stateSpecs.error_correction_level}</div>
                          <div><strong>State:</strong> {stateSpecs.state}</div>
                          <div><strong>IIN:</strong> {stateSpecs.iin}</div>
                        </div>
                      </div>
                    )}
                    <img
                      src={`data:image/png;base64,${barcodeImage}`}
                      alt={`Generated ${currentState} State PDF417 Barcode`}
                      className={`mx-auto border-2 rounded shadow-lg max-w-full h-auto ${currentState === 'NY' ? 'border-blue-300' : 'border-red-300'}`}
                      style={{ backgroundColor: '#f8fafc' }}
                    />
                    <div className="mt-4 space-x-4">
                      <Button onClick={downloadBarcode} variant="outline" className={currentState === 'NY' ? 'bg-blue-50 hover:bg-blue-100' : 'bg-red-50 hover:bg-red-100'}>
                        <Download className="mr-2 h-4 w-4" />
                        Download {currentState} Barcode
                      </Button>
                    </div>
                  </div>
                ) : (
                  <div className={`border-2 border-dashed rounded-lg p-8 text-gray-500 ${currentState === 'NY' ? 'border-blue-300 bg-blue-50' : 'border-red-300 bg-red-50'}`}>
                    <div className="mb-4">
                      <div className={`text-lg font-semibold mb-2 ${currentState === 'NY' ? 'text-blue-800' : 'text-red-800'}`}>
                        {currentState === 'NY' ? 'NY State' : 'Arkansas'} PDF417 Specifications
                      </div>
                      <div className={`grid grid-cols-2 gap-2 text-sm ${currentState === 'NY' ? 'text-blue-700' : 'text-red-700'}`}>
                        <div>• {currentState === 'NY' ? '20' : '15'} Columns ({currentState === 'NY' ? 'NY' : 'AR'} Standard)</div>
                        <div>• ~{currentState === 'NY' ? '18' : '20'} Rows (Data Dependent)</div>
                        <div>• Error Correction Level {currentState === 'NY' ? '6' : '5'}</div>
                        <div>• {currentState === 'NY' ? 'Very High' : 'High'} Damage Tolerance</div>
                      </div>
                    </div>
                    Click "Generate PDF417 Barcode" to create your {currentState === 'NY' ? 'NY State' : 'Arkansas'} barcode
                  </div>
                )}
              </div>
            </CardContent>
          </Card>

          {/* Raw Data Display */}
          <Card>
            <CardHeader>
              <CardTitle>{currentState} State AAMVA Raw Data Structure</CardTitle>
              <CardDescription>
                The data encoded in the PDF417 barcode following {currentState === 'NY' ? 'New York State AAMVA standard (IIN: 636001)' : 'Arkansas State AAMVA standard (IIN: 636021)'}
              </CardDescription>
            </CardHeader>
            <CardContent>
              <Textarea
                value={rawData}
                readOnly
                className="font-mono text-sm"
                rows={20}
                placeholder={`${currentState} State AAMVA raw data will appear here after barcode generation...`}
              />
              <div className={`mt-4 p-4 rounded-lg border aamva-info ${currentState === 'NY' ? 'bg-blue-50 border-blue-200' : 'bg-red-50 border-red-200'}`}>
                <h4 className={`font-semibold mb-3 ${currentState === 'NY' ? 'text-blue-900' : 'text-red-900'}`}>
                  {currentState} State AAMVA Field Codes:
                </h4>
                
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm">
                  <div className="space-y-1">
                    <h5 className="font-semibold text-gray-800">👤 Personal Information:</h5>
                    <div><strong>DCS:</strong> Last Name</div>
                    <div><strong>DAC:</strong> First Name</div>
                    <div><strong>DAD:</strong> Middle Name</div>
                    <div><strong>DBB:</strong> Date of Birth</div>
                    <div><strong>DBC:</strong> Sex {currentState === 'AR' ? '(1=M, 2=F)' : '(M/F)'}</div>
                    <div><strong>DAY:</strong> Eye Color</div>
                    <div><strong>DAU:</strong> Height {currentState === 'AR' ? '(inches)' : ''}</div>
                  </div>
                  
                  <div className="space-y-1">
                    <h5 className="font-semibold text-gray-800">📍 Address & License:</h5>
                    <div><strong>DAG:</strong> Address Street</div>
                    <div><strong>DAI:</strong> City</div>
                    <div><strong>DAJ:</strong> State ({currentState})</div>
                    <div><strong>DAK:</strong> Postal Code</div>
                    <div><strong>DAQ:</strong> {currentState} License Number</div>
                    <div><strong>DBA:</strong> Expiration Date</div>
                    <div><strong>DBD:</strong> Issue Date</div>
                  </div>
                </div>

                {currentState === 'AR' && (
                  <div className="mt-4 pt-3 border-t border-red-200">
                    <h5 className="font-semibold text-red-800 mb-2">Arkansas-Specific Fields:</h5>
                    <div className="grid grid-cols-2 gap-2 text-sm">
                      <div><strong>DDE/DDF/DDG:</strong> Name Truncation (N)</div>
                      <div><strong>DCA:</strong> Vehicle Class (D)</div>
                      <div><strong>DCF:</strong> Document Discriminator</div>
                      <div><strong>DCG:</strong> Country (USA)</div>
                      <div><strong>DCK:</strong> Inventory Control</div>
                      <div><strong>DDA:</strong> Compliance Type (N)</div>
                      <div><strong>DDB:</strong> Card Revision Date</div>
                      <div><strong>DDK:</strong> Organ Donor (1=Yes)</div>
                    </div>
                  </div>
                )}
                
                <div className="mt-3 pt-3 border-t border-gray-200">
                  <div className="text-xs text-gray-600">
                    <strong>{currentState} State IIN:</strong> {currentState === 'NY' ? '636001' : '636021'} ({currentState === 'NY' ? 'New York Department of Motor Vehicles' : 'Arkansas Department of Motor Vehicles'})
                  </div>
                </div>
              </div>
            </CardContent>
          </Card>

          {/* History Section */}
          <Card>
            <CardHeader>
              <div className="flex items-center justify-between">
                <div>
                  <CardTitle>Generation History</CardTitle>
                  <CardDescription>Recent barcode generations</CardDescription>
                </div>
                <div className="space-x-2">
                  <Button
                    variant="outline" 
                    size="sm"
                    onClick={() => setShowHistory(!showHistory)}
                  >
                    <History className="mr-2 h-4 w-4" />
                    {showHistory ? 'Hide' : 'Show'} History
                  </Button>
                  {history.length > 0 && (
                    <Button
                      variant="outline" 
                      size="sm"
                      onClick={clearHistory}
                    >
                      Clear History
                    </Button>
                  )}
                </div>
              </div>
            </CardHeader>
            {showHistory && (
              <CardContent>
                {history.length === 0 ? (
                  <p className="text-gray-500 text-center py-4">No barcode generations yet</p>
                ) : (
                  <div className="space-y-2">
                    {history.map((item) => (
                      <div key={item.id} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                        <div>
                          <div className="font-medium">{item.full_name}</div>
                          <div className="text-sm text-gray-500">License: {item.license_number}</div>
                        </div>
                        <div className="text-sm text-gray-500">
                          {new Date(item.created_at).toLocaleDateString()}
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </CardContent>
            )}
          </Card>
        </div>
      </div>

      {/* Educational Footer */}
      <div className="mt-12 p-6 bg-gradient-to-r from-blue-50 to-red-50 border-l-4 border-blue-400 rounded-r-lg">
        <div className="flex items-start">
          <div className="flex-shrink-0">
            <svg className="h-6 w-6 text-blue-500" viewBox="0 0 20 20" fill="currentColor">
              <path fillRule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7-4a1 1 0 11-2 0 1 1 0 012 0zM9 9a1 1 0 000 2v3a1 1 0 001 1h1a1 1 0 100-2v-3a1 1 0 00-1-1H9z" clipRule="evenodd" />
            </svg>
          </div>
          <div className="ml-3">
            <h3 className="text-sm font-medium text-blue-800">Multi-State Educational PDF417 Generator</h3>
            <div className="mt-2 text-sm text-gray-700 space-y-2">
              <p>This tool generates real PDF417 barcodes following official state specifications for educational purposes:</p>
              
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mt-3">
                <div className="bg-blue-100 p-3 rounded">
                  <h4 className="font-semibold text-blue-800">🗽 New York State</h4>
                  <ul className="text-xs text-blue-700 mt-1">
                    <li>• 20 columns, Level 6 error correction</li>
                    <li>• IIN: 636001 (NY DMV)</li>
                    <li>• High damage tolerance</li>
                  </ul>
                </div>
                
                <div className="bg-red-100 p-3 rounded">
                  <h4 className="font-semibold text-red-800">🏛️ Arkansas State</h4>
                  <ul className="text-xs text-red-700 mt-1">
                    <li>• 15 columns, Level 5 error correction</li>
                    <li>• IIN: 636021 (AR DMV)</li>
                    <li>• Complete AAMVA compliance</li>
                  </ul>
                </div>
              </div>
              
              <div className="mt-4 p-3 bg-yellow-100 rounded border border-yellow-300">
                <p className="text-sm font-semibold text-yellow-800">⚠️ Educational Use Only</p>
                <p className="text-xs text-yellow-700 mt-1">
                  Do not use this tool to create fraudulent documents. This generator is designed 
                  for educational purposes to demonstrate AAMVA PDF417 barcode structure and state compliance standards.
                </p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default BarcodeGenerator;