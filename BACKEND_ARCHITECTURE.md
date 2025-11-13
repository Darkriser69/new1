# Forensic Extractor - Backend Architecture Flowchart

## 🔧 Backend Forensic Analysis Engine Architecture

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                           FORENSIC EXTRACTOR v3 BACKEND                          │
│                              Core Analysis Engine                               │
└─────────────────────────────────────────────────────────────────────────────────┘

┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   User Input    │───▶│ Command Line    │───▶│ Image Path      │
│                 │    │ Arguments       │    │ Validation      │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                                                         │
                                                         ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│ Output Directory│◀───│ Directory Setup │◀───│ Case ID Setup   │
│ Structure       │    │                 │    │                 │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │
         ▼
┌─────────────────────────────────────────────────────────────────────────────────┐
│                              PYTK3 IMAGE ANALYSIS                              │
└─────────────────────────────────────────────────────────────────────────────────┘

┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│ Disk Image      │───▶│ Volume Info     │───▶│ Filesystem      │
│ Loading         │    │ Detection       │    │ Detection       │
│ (pytsk3.Img_Info)│    │ (pytsk3.Volume) │    │ (pytsk3.FS_Info)│
└─────────────────┘    └─────────────────┘    └─────────────────┘
                                                         │
                                                         ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│ Partition       │───▶│ Filesystem      │───▶│ Main Extraction │
│ Analysis        │    │ Mounting        │    │ Pipeline        │
│                 │    │                 │    │                 │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                                                         │
                                                         ▼
┌─────────────────────────────────────────────────────────────────────────────────┐
│                              FILE SYSTEM TRAVERSAL                             │
└─────────────────────────────────────────────────────────────────────────────────┘

┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│ Recursive       │───▶│ File            │───▶│ File            │
│ Directory Walk  │    │ Classification  │    │ Extraction      │
│ (extract_files_ │    │                 │    │                 │
│  recursive)     │    │                 │    │                 │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│ Normal Files    │    │ Hidden Files    │    │ Deleted Files   │
│ Directory       │    │ Directory       │    │ Directory       │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│ Suspicious      │    │ File Content    │    │ Metadata        │
│ File Detection  │    │ Extraction      │    │ Collection      │
│                 │    │                 │    │                 │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                                                         │
                                                         ▼
┌─────────────────────────────────────────────────────────────────────────────────┐
│                              UNALLOCATED SPACE CARVING                         │
└─────────────────────────────────────────────────────────────────────────────────┘

┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│ foremost        │───▶│ File Carving    │───▶│ Recovered       │
│ Integration     │    │ Process         │    │ Files Directory │
│ (carve_unallocated)│    │                 │    │                 │
└─────────────────┘    └─────────────────┘    └─────────────────┘

┌─────────────────────────────────────────────────────────────────────────────────┐
│                              ARTIFACT EXTRACTION PIPELINE                      │
└─────────────────────────────────────────────────────────────────────────────────┘

┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│ Browser         │───▶│ Chat Messages   │───▶│ Email Files     │
│ Artifacts       │    │                 │    │                 │
│                 │    │                 │    │                 │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│ • Chrome History│    │ • WhatsApp Logs │    │ • PST Files     │
│ • Firefox Bkmks │    │ • Telegram Data │    │ • MBOX Archives │
│ • Safari Cookies│    │ • Signal Msgs   │    │ • EML Messages  │
└─────────────────┘    └─────────────────┘    └─────────────────┘

┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│ Cloud Sync      │───▶│ Executables     │───▶│ Network Traces  │
│ Data            │    │                 │    │                 │
│                 │    │                 │    │                 │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│ • Dropbox Artif │    │ • PE File Anal │    │ • DNS Cache     │
│ • Google Drive   │    │ • Script Detect│    │ • Connection    │
│ • OneDrive Sync │    │ • Suspicious    │    │   Logs          │
└─────────────────┘    └─────────────────┘    └─────────────────┘

┌─────────────────┐
│ Sensitive Data   │
│                 │
└─────────────────┘
         │
         ▼
┌─────────────────┐
│ • Encrypted     │
│   Files         │
│ • Password      │
│   Managers      │
│ • Key Files     │
└─────────────────┘

┌─────────────────────────────────────────────────────────────────────────────────┐
│                              TIMELINE GENERATION                               │
└─────────────────────────────────────────────────────────────────────────────────┘

┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│ File Metadata   │───▶│ Timestamp       │───▶│ Chronological   │
│ Collection      │    │ Analysis        │    │ Sorting         │
│                 │    │                 │    │                 │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                                                         │
                                                         ▼
┌─────────────────────────────────────────────────────────────────────────────────┐
│                              ANOMALY DETECTION                                 │
└─────────────────────────────────────────────────────────────────────────────────┘

┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│ Future Date     │───▶│ Bulk Deletion   │───▶│ Suspicious      │
│ Detection       │    │ Detection       │    │ Pattern Analysis│
│                 │    │                 │    │                 │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│ Timeline JSON   │◀───│ Anomalies       │◀───│ Pattern         │
│ Generation      │    │ Detection       │    │ Recognition     │
└─────────────────┘    └─────────────────┘    └─────────────────┘

┌─────────────────────────────────────────────────────────────────────────────────┐
│                              OUTPUT ORGANIZATION                                │
└─────────────────────────────────────────────────────────────────────────────────┘

┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│ Directory       │───▶│ File            │───▶│ Metadata        │
│ Structure       │    │ Categorization  │    │ Generation      │
│ Creation        │    │                 │    │                 │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                                                         │
                                                         ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│ Case Summary    │───▶│ Statistics      │───▶│ Report          │
│ Generation      │    │ Generation      │    │ Creation        │
│                 │    │                 │    │                 │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                                                         │
                                                         ▼
┌─────────────────────────────────────────────────────────────────────────────────┐
│                              FINAL OUTPUT STRUCTURE                             │
└─────────────────────────────────────────────────────────────────────────────────┘

┌─────────────────┐
│ output/         │
│ └── case_id/    │
│     ├── normal/ │
│     ├── hidden/ │
│     ├── deleted/│
│     ├── recovered/│
│     └── artifacts/│
│         ├── browser/│
│         ├── chat/   │
│         ├── email/  │
│         ├── cloud/  │
│         ├── executables/│
│         ├── network/│
│         ├── sensitive/│
│         └── timeline/│
│             ├── timeline.json│
│             └── anomalies.txt│
│     ├── suspicious_files.txt│
│     └── deleted_files.txt  │
└─────────────────┘

┌─────────────────────────────────────────────────────────────────────────────────┐
│                              KEY TECHNOLOGIES                                  │
└─────────────────────────────────────────────────────────────────────────────────┘

┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│ pytsk3          │    │ python-magic    │    │ sqlite3         │
│ • Disk Image    │    │ • File Type     │    │ • Database      │
│   Analysis      │    │   Detection     │    │   Operations    │
│ • Filesystem    │    │ • MIME Type     │    │ • Artifact      │
│   Access        │    │   Recognition   │    │   Storage       │
└─────────────────┘    └─────────────────┘    └─────────────────┘

┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│ foremost        │    │ subprocess      │    │ logging         │
│ • File Carving  │    │ • External      │    │ • Error         │
│ • Recovery      │    │   Tool           │    │   Handling      │
│ • Unallocated   │    │   Integration    │    │ • Progress      │
│   Space         │    │                 │    │   Tracking     │
└─────────────────┘    └─────────────────┘    └─────────────────┘

┌─────────────────────────────────────────────────────────────────────────────────┐
│                              ERROR HANDLING & LOGGING                           │
└─────────────────────────────────────────────────────────────────────────────────┘

┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│ Input           │───▶│ Processing      │───▶│ Output          │
│ Validation      │    │ Error Handling  │    │ Validation      │
│                 │    │                 │    │                 │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│ • Path Checks   │    │ • Exception     │    │ • File Integrity│
│ • File Exists   │    │   Handling      │    │ • Directory     │
│ • Permissions   │    │ • Graceful      │    │   Structure     │
│                 │    │   Degradation   │    │ • Metadata      │
└─────────────────┘    └─────────────────┘    └─────────────────┘

┌─────────────────────────────────────────────────────────────────────────────────┐
│                              PERFORMANCE OPTIMIZATION                           │
└─────────────────────────────────────────────────────────────────────────────────┘

┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│ Streaming       │───▶│ Memory          │───▶│ Parallel        │
│ File Processing │    │ Management      │    │ Processing      │
│                 │    │                 │    │                 │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│ • Chunked       │    │ • Efficient     │    │ • Multi-thread  │
│   Reading       │    │   Buffering     │    │   Artifact      │
│ • Progress      │    │ • Garbage       │    │   Extraction    │
│   Tracking      │    │   Collection    │    │ • Concurrent    │
│                 │    │                 │    │   File I/O      │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

## 🔧 Core Functions Overview

### **Main Processing Functions**
- `main()` - Entry point and orchestration
- `extract_files_recursive()` - Core file system traversal
- `carve_unallocated()` - Unallocated space recovery

### **Artifact Extraction Functions**
- `extract_browser_artifacts()` - Browser data extraction
- `extract_chat_artifacts()` - Messaging app data
- `extract_email_artifacts()` - Email file processing
- `extract_cloud_artifacts()` - Cloud sync data
- `extract_executables()` - Binary file analysis
- `extract_network_artifacts()` - Network trace extraction
- `extract_sensitive_artifacts()` - Encrypted/sensitive data

### **Analysis Functions**
- Timeline generation and anomaly detection
- Suspicious file identification
- Metadata collection and analysis

## 🎯 Key Architectural Decisions

1. **Modular Design**: Each artifact type has dedicated extraction functions
2. **Error Resilience**: Comprehensive error handling at each stage
3. **Memory Efficiency**: Streaming file processing for large images
4. **Extensibility**: Easy to add new artifact types and analysis modules
5. **Cross-Platform**: Uses standard Python libraries for portability