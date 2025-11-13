# Forensic Extractor Web UI

A modern, responsive web interface for the Forensic Extractor tool. This frontend provides an intuitive dashboard for managing forensic cases, viewing extracted artifacts, and analyzing timeline data.

## Features

- **Dashboard**: Overview of all forensic cases with key statistics
- **Case Management**: View and manage individual forensic cases
- **Artifact Browser**: Explore extracted artifacts by category (browser, chat, email, etc.)
- **Timeline Analysis**: Visual timeline of file modifications and anomalies
- **File Viewer**: View content of extracted files directly in the browser
- **Reports**: Generate and view forensic reports
- **Settings**: Configure extraction parameters

## Setup

1. **Install Python dependencies:**
   ```bash
   cd frontend
   pip install -r requirements.txt
   ```

2. **Run the Flask application:**
   ```bash
   python app.py
   ```

3. **Access the web interface:**
   Open your browser and navigate to `http://localhost:5000`

## Usage

### Dashboard
- View overview statistics of all forensic cases
- See recent cases and artifact type distribution
- Quick access to case details

### Cases
- Browse all forensic cases in a grid layout
- View case statistics including suspicious files and anomalies
- Click on any case to view detailed information

### Case Details
- **Artifacts Tab**: Browse extracted artifacts by category
- **Timeline Tab**: View chronological file modification timeline
- **Suspicious Files Tab**: Review flagged suspicious files
- **Deleted Files Tab**: Examine recovered deleted files

### File Viewer
- Click on any file to view its content
- Supports text files, CSV data, and JSON files
- Binary files show size information

### Settings
- Configure disk image path for extraction
- Set case ID for new extractions
- Run forensic extraction directly from the web interface

## API Endpoints

The Flask backend provides the following REST API endpoints:

- `GET /api/cases` - Get list of all cases
- `GET /api/cases/<case_id>` - Get detailed case information
- `GET /api/cases/<case_id>/artifacts/<type>` - Get artifacts of specific type
- `GET /api/cases/<case_id>/files/<path>` - Get file content
- `POST /api/run-extraction` - Run forensic extraction

## Technology Stack

- **Backend**: Flask (Python)
- **Frontend**: HTML5, CSS3, JavaScript (ES6+)
- **Styling**: Custom CSS with modern dark theme
- **Icons**: Font Awesome
- **Fonts**: Inter (Google Fonts)

## Design Features

- **Dark Theme**: Modern dark interface optimized for forensic analysis
- **Responsive Design**: Works on desktop, tablet, and mobile devices
- **Interactive Elements**: Smooth animations and hover effects
- **Accessibility**: High contrast colors and keyboard navigation support
- **Performance**: Efficient data loading and caching

## Browser Compatibility

- Chrome 90+
- Firefox 88+
- Safari 14+
- Edge 90+

## Development

To modify the frontend:

1. Edit HTML templates in `templates/`
2. Update styles in `static/css/style.css`
3. Modify JavaScript functionality in `static/js/app.js`
4. Restart the Flask application to see changes

## Security Notes

- The web interface is designed for local forensic analysis
- No authentication is implemented (suitable for single-user environments)
- File access is restricted to the configured output directory
- Consider implementing authentication for multi-user environments