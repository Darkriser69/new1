# Forensic Extractor - Project Overview

## 🔍 Project Description

The **Forensic Extractor** is a comprehensive digital forensics tool designed to analyze disk images and extract forensic artifacts. It combines a powerful Python backend engine with a modern web-based frontend interface, providing both command-line and graphical user interfaces for forensic analysis.

## 🏗️ Architecture Overview

The project follows a **client-server architecture** with two main components:

### Backend Engine (`backend/`)
- **Core Engine**: `forensic_extractor_v3.py` - Advanced forensic analysis tool
- **Technology**: Python 3 with pytsk3 for disk image analysis
- **Capabilities**: Multi-filesystem support, partition analysis, artifact extraction

### Frontend Interface (`frontend/`)
- **Web Server**: Flask-based REST API (`app.py`)
- **User Interface**: Modern HTML5/CSS3/JavaScript dashboard
- **Technology**: Flask, HTML5, CSS3, JavaScript (ES6+)

## 🚀 Key Features

### 🔧 Backend Capabilities

#### **Disk Image Analysis**
- **Multi-filesystem Support**: ext, NTFS, FAT, and other filesystems
- **Partition Support**: Automatic partition detection and mounting
- **No Mount Required**: Direct analysis without mounting disk images

#### **Artifact Extraction**
- **Browser Artifacts**: Chrome, Firefox, Safari history, bookmarks, cookies
- **Chat Messages**: WhatsApp, Telegram, Signal, Discord logs
- **Email Files**: PST, MBOX, EML format support
- **Cloud Sync**: Dropbox, Google Drive, OneDrive artifacts
- **Executables**: PE files, scripts, and suspicious binaries
- **Network Traces**: Connection logs, DNS cache, network configurations
- **Sensitive Data**: Encrypted files, password managers, key files

#### **Advanced Analysis**
- **Timeline Generation**: Chronological file modification timeline
- **Anomaly Detection**: Future dates, bulk deletions, suspicious patterns
- **Deleted File Recovery**: Carving deleted/unallocated files using foremost
- **Suspicious File Detection**: Flagging potentially malicious files

### 🎨 Frontend Features

#### **Dashboard Interface**
- **Case Overview**: Visual statistics and case management
- **Modern UI**: Dark theme optimized for forensic analysis
- **Responsive Design**: Works on desktop, tablet, and mobile

#### **Case Management**
- **Case Browser**: Grid view of all forensic cases
- **Case Details**: Comprehensive case information and statistics
- **Case Deletion**: Safe case removal with confirmation (NEW FEATURE)

#### **Analysis Tools**
- **Artifact Browser**: Category-based artifact exploration
- **Timeline Viewer**: Interactive timeline visualization
- **File Viewer**: Direct file content viewing in browser
- **Suspicious Files**: Review flagged suspicious files
- **Deleted Files**: Examine recovered deleted files

#### **Extraction Management**
- **Settings Panel**: Configure extraction parameters
- **Web-based Extraction**: Run forensic analysis from web interface
- **Progress Tracking**: Real-time extraction status

## 📁 Project Structure

```
forensic-extractor/
├── backend/                          # Forensic analysis engine
│   ├── forensic_extractor_v3.py      # Main extraction script
│   ├── fake_forensic_image.dd        # Test disk image
│   ├── fake_forensic_image_manifest.txt
│   ├── setup_fake_image.sh           # Test image generator
│   ├── requirements.txt              # Python dependencies
│   ├── README.md                     # Backend documentation
│   ├── venv/                         # Virtual environment
│   └── output/                       # Sample extracted data
├── frontend/                         # Web interface
│   ├── app.py                        # Flask web server
│   ├── templates/index.html          # Main web page
│   ├── static/
│   │   ├── css/style.css            # Modern dark theme styling
│   │   └── js/app.js                # Frontend JavaScript
│   ├── requirements.txt             # Flask dependencies
│   ├── README.md                    # Frontend documentation
│   └── venv/                        # Virtual environment
├── output/                          # Extracted forensic data
│   ├── [case_id]/                   # Individual case directories
│   │   ├── artifacts/               # Categorized artifacts
│   │   ├── normal/                  # Regular files
│   │   ├── hidden/                  # Hidden files
│   │   ├── deleted/                # Recovered deleted files
│   │   ├── recovered/               # Carved files
│   │   ├── suspicious_files.txt     # Flagged files list
│   │   └── deleted_files.txt        # Deleted files list
├── start_web_ui.sh                  # Automated startup script
├── venv/                           # Root virtual environment
└── PROJECT_OVERVIEW.md             # This document
```

## 🛠️ Technology Stack

### Backend Technologies
- **Python 3.13**: Core programming language
- **pytsk3**: Disk image analysis and filesystem access
- **python-magic**: File type detection
- **sqlite3**: Database operations
- **subprocess**: External tool integration (foremost)
- **logging**: Comprehensive logging system

### Frontend Technologies
- **Flask 2.3.3**: Web framework and REST API
- **HTML5**: Semantic markup
- **CSS3**: Modern styling with gradients and animations
- **JavaScript ES6+**: Interactive functionality
- **Font Awesome**: Icon library
- **Google Fonts (Inter)**: Typography

### External Tools
- **foremost**: File carving and recovery
- **sqlite3**: Database analysis

## 🔌 API Endpoints

The Flask backend provides a comprehensive REST API:

### Case Management
- `GET /api/cases` - List all forensic cases
- `GET /api/cases/<case_id>` - Get detailed case information
- `DELETE /api/cases/<case_id>` - Delete case and all data *(NEW)*

### Artifact Access
- `GET /api/cases/<case_id>/artifacts/<type>` - Get artifacts by category
- `GET /api/cases/<case_id>/files/<path>` - Get file content
- `GET /api/cases/<case_id>/download/<path>` - Download files

### Analysis Operations
- `POST /api/run-extraction` - Execute forensic extraction
- `GET /api/browse/<path>` - Browse directory structure

## 🚀 Getting Started

### Quick Start (Recommended)
```bash
# Make executable and run automated setup
chmod +x start_web_ui.sh
./start_web_ui.sh
```

### Manual Setup

#### Backend Setup
```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
./setup_fake_image.sh  # Generate test image
```

#### Frontend Setup
```bash
cd frontend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python app.py
```

### Access Points
- **Web Interface**: `http://localhost:5000`
- **API Base**: `http://localhost:5000/api/`

## 🎯 Use Cases

### Digital Forensics
- **Incident Response**: Rapid analysis of compromised systems
- **Evidence Collection**: Systematic artifact extraction
- **Timeline Analysis**: Chronological event reconstruction
- **Malware Analysis**: Suspicious file identification

### Security Research
- **Threat Intelligence**: Pattern analysis across multiple cases
- **Behavioral Analysis**: User activity reconstruction
- **Data Recovery**: Deleted file restoration

### Compliance & Auditing
- **Data Discovery**: Sensitive information identification
- **Policy Enforcement**: Unauthorized software detection
- **Audit Trails**: Comprehensive activity logging

## 🔒 Security Considerations

### Design Philosophy
- **Local Analysis**: Designed for isolated forensic environments
- **No Network Exposure**: All analysis performed locally
- **Data Isolation**: Restricted file system access

### Security Features
- **Path Traversal Protection**: Secure file access controls
- **Input Validation**: Comprehensive parameter validation
- **Error Handling**: Secure error messages without information leakage

### Recommendations
- **Authentication**: Consider implementing for multi-user environments
- **Network Security**: Use VPN/tunneling for remote access
- **Data Encryption**: Encrypt sensitive case data at rest

## 🔄 Recent Enhancements

### Case Deletion Feature (Latest)
- **Safe Deletion**: Confirmation modal with warning
- **Complete Removal**: Deletes all case data and artifacts
- **User Feedback**: Success/error notifications
- **UI Integration**: Seamless integration with existing interface

### Previous Improvements
- **Enhanced Error Handling**: Better error messages and debugging
- **Improved UI**: Modern dark theme and responsive design
- **API Expansion**: Comprehensive REST API endpoints
- **Performance Optimization**: Efficient data loading and caching

## 📊 Performance Characteristics

### Scalability
- **Concurrent Cases**: Supports multiple simultaneous cases
- **Large Images**: Handles multi-gigabyte disk images
- **Memory Efficient**: Streaming file processing

### Compatibility
- **Cross-Platform**: Linux, macOS, Windows support
- **Browser Support**: Chrome 90+, Firefox 88+, Safari 14+, Edge 90+
- **Filesystem Support**: ext, NTFS, FAT, HFS+, and more

## 🛣️ Future Roadmap

### Planned Features
- **Advanced Analytics**: Machine learning-based anomaly detection
- **Report Generation**: Automated forensic report creation
- **Plugin System**: Extensible artifact extraction modules
- **Multi-user Support**: Authentication and role-based access
- **Cloud Integration**: Secure cloud storage for case data

### Technical Improvements
- **Performance Optimization**: Parallel processing and caching
- **Enhanced UI**: Advanced visualization and filtering
- **API Expansion**: Additional analysis endpoints
- **Documentation**: Comprehensive user guides and API docs

## 📞 Support & Documentation

### Documentation
- **Backend README**: `backend/README.md`
- **Frontend README**: `frontend/README.md`
- **API Documentation**: Available through Flask debug mode

### Getting Help
- **Logs**: Check application logs for detailed error information
- **Debug Mode**: Enable Flask debug mode for development
- **Community**: Open source project with community contributions

---

**Forensic Extractor** - A comprehensive, modern digital forensics platform combining powerful analysis capabilities with an intuitive web interface for efficient forensic investigations.