// Forensic Extractor Web UI JavaScript
class ForensicApp {
    constructor() {
        this.currentCase = null;
        this.cases = [];
        this.init();
    }

    init() {
        this.setupEventListeners();
        this.loadCases();
    }

    setupEventListeners() {
        // Sidebar navigation
        document.querySelectorAll('.menu-item').forEach(item => {
            item.addEventListener('click', (e) => {
                e.preventDefault();
                const page = item.dataset.page;
                this.showPage(page);
            });
        });

        // Tab navigation
        document.querySelectorAll('.tab-btn').forEach(btn => {
            btn.addEventListener('click', (e) => {
                const tab = btn.dataset.tab;
                this.showTab(tab);
            });
        });

        // New extraction button
        document.getElementById('newExtractionBtn').addEventListener('click', () => {
            this.showPage('settings');
        });

        // Back to cases button
        document.getElementById('backToCasesBtn').addEventListener('click', () => {
            this.showPage('cases');
        });

        // Refresh cases button
        document.getElementById('refreshCasesBtn').addEventListener('click', () => {
            this.loadCases();
        });


        // Extraction form
        document.getElementById('extractionForm').addEventListener('submit', (e) => {
            e.preventDefault();
            this.runExtraction();
        });

        // File selection for image path
        document.getElementById('selectImageBtn').addEventListener('click', () => {
            document.getElementById('imageFileInput').click();
        });

        document.getElementById('imageFileInput').addEventListener('change', (e) => {
            const file = e.target.files[0];
            if (file) {
                // For security reasons, browsers don't provide full file paths
                // We'll show the filename and let the user know they need to provide the full path
                const fileName = file.name;
                const currentPath = document.getElementById('imagePath').value;
                const directory = currentPath.substring(0, currentPath.lastIndexOf('/') + 1);
                const newPath = directory + fileName;
                
                document.getElementById('imagePath').value = newPath;
                this.showSuccess(`Selected file: ${fileName}. Path updated to: ${newPath}`);
            }
        });

        // Modal close
        document.getElementById('modalClose').addEventListener('click', () => {
            this.closeModal();
        });

        // Close modal on outside click
        document.getElementById('fileModal').addEventListener('click', (e) => {
            if (e.target.id === 'fileModal') {
                this.closeModal();
            }
        });

        // Browse Modal close
        document.getElementById('browseModalClose').addEventListener('click', () => {
            this.closeBrowseModal();
        });

        // Close browse modal on outside click
        document.getElementById('browseModal').addEventListener('click', (e) => {
            if (e.target.id === 'browseModal') {
                this.closeBrowseModal();
            }
        });

        // Delete modal event listeners
        document.getElementById('deleteModalClose').addEventListener('click', () => {
            this.closeDeleteModal();
        });

        document.getElementById('cancelDeleteBtn').addEventListener('click', () => {
            this.closeDeleteModal();
        });

        document.getElementById('confirmDeleteBtn').addEventListener('click', () => {
            this.confirmDelete();
        });

        // Close delete modal on outside click
        document.getElementById('deleteModal').addEventListener('click', (e) => {
            if (e.target.id === 'deleteModal') {
                this.closeDeleteModal();
            }
        });
    }

    showPage(page) {
        console.log('showPage called with:', page);
        // Hide all pages
        document.querySelectorAll('.page').forEach(p => p.classList.remove('active'));
        
        // Show selected page
        const pageElement = document.getElementById(page + 'Page');
        if (!pageElement) {
            console.error(`Page element not found: ${page}Page`);
            return;
        }
        pageElement.classList.add('active');
        
        // Update active menu item
        document.querySelectorAll('.menu-item').forEach(item => {
            item.classList.remove('active');
            if (item.dataset.page === page) {
                item.classList.add('active');
            }
        });

        // Update page title
        const titles = {
            cases: { title: 'Forensic Cases', subtitle: 'Manage and analyze forensic cases' },
            reports: { title: 'Reports & Analytics', subtitle: 'Generate and view forensic reports' },
            settings: { title: 'New Case', subtitle: 'Create a new forensic extraction case' },
            caseDetails: { title: 'Case Details', subtitle: 'Detailed analysis of forensic artifacts' }
        };

        const pageInfo = titles[page];
        if (pageInfo) {
            document.getElementById('pageTitle').textContent = pageInfo.title;
            document.getElementById('pageSubtitle').textContent = pageInfo.subtitle;
        } else {
            console.error(`Page info not found for page: ${page}`);
            // Set default values if pageInfo is undefined
            document.getElementById('pageTitle').textContent = 'Page';
            document.getElementById('pageSubtitle').textContent = 'Page content';
        }

        // Load page-specific data
        switch (page) {
            case 'cases':
                this.loadCases();
                break;
        }
    }

    showTab(tab) {
        // Hide all tab panes
        document.querySelectorAll('.tab-pane').forEach(pane => pane.classList.remove('active'));
        
        // Show selected tab pane
        document.getElementById(tab + 'Tab').classList.add('active');
        
        // Update active tab button
        document.querySelectorAll('.tab-btn').forEach(btn => {
            btn.classList.remove('active');
            if (btn.dataset.tab === tab) {
                btn.classList.add('active');
            }
        });

        // Load tab-specific data
        if (this.currentCase) {
            switch (tab) {
                case 'artifacts':
                    this.loadArtifacts(this.currentCase.case_id);
                    break;
                case 'timeline':
                    this.loadTimeline(this.currentCase.case_id);
                    break;
                case 'suspicious':
                    this.loadSuspiciousFiles(this.currentCase.case_id);
                    break;
                case 'deleted':
                    this.loadDeletedFiles(this.currentCase.case_id);
                    break;
            }
        }
    }


    async loadCases() {
        try {
            this.showLoading();
            const response = await fetch('/api/cases');
            const data = await response.json();
            
            if (data.success) {
                this.cases = data.cases;
                this.renderCases();
            } else {
                this.showError('Failed to load cases');
            }
        } catch (error) {
            this.showError('Error loading cases: ' + error.message);
        } finally {
            this.hideLoading();
        }
    }

    async loadCaseDetails(caseId) {
        try {
            this.showLoading();
            const response = await fetch(`/api/cases/${caseId}`);
            const data = await response.json();
            
            if (data.success) {
                this.currentCase = data.case;
                console.log('Loading case details for:', caseId);
                this.showPage('caseDetails');
                this.renderCaseDetails();
            } else {
                this.showError('Failed to load case details');
            }
        } catch (error) {
            console.error('Error in loadCaseDetails:', error);
            this.showError('Error loading case details: ' + error.message);
        } finally {
            this.hideLoading();
        }
    }

    async loadArtifacts(caseId) {
        const artifactTypes = ['browser', 'chat', 'email', 'cloud', 'executables', 'network', 'sensitive', 'timeline'];
        const container = document.getElementById('artifactCategories');
        container.innerHTML = '';

        for (const type of artifactTypes) {
            try {
                const response = await fetch(`/api/cases/${caseId}/artifacts/${type}`);
                const data = await response.json();
                
                if (data.success && data.artifacts.length > 0) {
                    const categoryDiv = this.createArtifactCategory(type, data.artifacts);
                    container.appendChild(categoryDiv);
                }
            } catch (error) {
                console.error(`Error loading ${type} artifacts:`, error);
            }
        }
    }

    async loadTimeline(caseId) {
        const container = document.getElementById('timelineContainer');
        container.innerHTML = '<div class="text-center text-muted">Loading timeline...</div>';

        try {
            const response = await fetch(`/api/cases/${caseId}`);
            const data = await response.json();
            
            if (data.success && data.case.timeline_data) {
                this.renderTimeline(data.case.timeline_data);
            } else {
                container.innerHTML = '<div class="text-center text-muted">No timeline data available</div>';
            }
        } catch (error) {
            container.innerHTML = '<div class="text-center text-danger">Error loading timeline</div>';
        }
    }

    async loadSuspiciousFiles(caseId) {
        const container = document.getElementById('suspiciousFilesList');
        container.innerHTML = '<div class="text-center text-muted">Loading suspicious files...</div>';

        try {
            const response = await fetch(`/api/cases/${caseId}`);
            const data = await response.json();
            
            if (data.success && data.case.suspicious_files) {
                this.renderFileList(container, data.case.suspicious_files, 'suspicious');
            } else {
                container.innerHTML = '<div class="text-center text-muted">No suspicious files found</div>';
            }
        } catch (error) {
            container.innerHTML = '<div class="text-center text-danger">Error loading suspicious files</div>';
        }
    }

    async loadDeletedFiles(caseId) {
        const container = document.getElementById('deletedFilesList');
        container.innerHTML = '<div class="text-center text-muted">Loading deleted files...</div>';

        try {
            const response = await fetch(`/api/cases/${caseId}`);
            const data = await response.json();
            
            if (data.success && data.case.deleted_files) {
                this.renderFileList(container, data.case.deleted_files, 'deleted');
            } else {
                container.innerHTML = '<div class="text-center text-muted">No deleted files found</div>';
            }
        } catch (error) {
            container.innerHTML = '<div class="text-center text-danger">Error loading deleted files</div>';
        }
    }

    



    renderCases() {
        const container = document.getElementById('casesGrid');
        container.innerHTML = '';

        if (this.cases.length === 0) {
            container.innerHTML = '<div class="text-center text-muted">No cases found</div>';
            return;
        }

        this.cases.forEach(case_ => {
            const caseCard = document.createElement('div');
            caseCard.className = 'case-card';
            caseCard.innerHTML = `
                <div class="case-card-header">
                    <div class="case-card-title">${case_.name}</div>
                    <div class="case-card-date">${new Date(case_.last_modified).toLocaleDateString()}</div>
                </div>
                <div class="case-card-stats">
                    <div class="case-stat">
                        <div class="case-stat-value">${case_.suspicious_count}</div>
                        <div class="case-stat-label">Suspicious</div>
                    </div>
                    <div class="case-stat">
                        <div class="case-stat-value">${case_.anomalies_count}</div>
                        <div class="case-stat-label">Anomalies</div>
                    </div>
                    <div class="case-stat">
                        <div class="case-stat-value">${case_.file_counts.normal}</div>
                        <div class="case-stat-label">Normal Files</div>
                    </div>
                    <div class="case-stat">
                        <div class="case-stat-value">${case_.file_counts.deleted}</div>
                        <div class="case-stat-label">Deleted Files</div>
                    </div>
                </div>
                <div class="case-card-footer">
                    <span class="case-status completed">Completed</span>
                    <div class="case-card-actions">
                        <button class="btn btn-primary" onclick="app.loadCaseDetails('${case_.case_id}')">
                            View Details
                        </button>
                        <button class=\"btn btn-secondary\" onclick=\"window.openReportModal && window.openReportModal('${case_.case_id}')\">
                            <i class=\"fas fa-file-alt\"></i> View Report
                        </button>
                        <button class="btn btn-danger" onclick="app.deleteCase('${case_.case_id}', '${case_.name}')">
                            <i class="fas fa-trash"></i>
                        </button>
                    </div>
                </div>
            `;
            container.appendChild(caseCard);
        });
    }

    renderCaseDetails() {
        if (!this.currentCase) return;

        // Update page title
        document.getElementById('caseDetailsTitle').textContent = this.currentCase.name;
        document.getElementById('caseDetailsSubtitle').textContent = 
            `Case ID: ${this.currentCase.case_id} | Last Modified: ${new Date(this.currentCase.last_modified).toLocaleString()}`;

        // Render case info
        const infoGrid = document.getElementById('caseInfoGrid');
        infoGrid.innerHTML = `
            <div class="info-item">
                <div class="info-label">Case ID</div>
                <div class="info-value">${this.currentCase.case_id}</div>
            </div>
            <div class="info-item">
                <div class="info-label">Suspicious Files</div>
                <div class="info-value">${this.currentCase.suspicious_count}</div>
            </div>
            <div class="info-item">
                <div class="info-label">Anomalies</div>
                <div class="info-value">${this.currentCase.anomalies_count}</div>
            </div>
            <div class="info-item">
                <div class="info-label">Timeline Entries</div>
                <div class="info-value">${this.currentCase.timeline_count}</div>
            </div>
            <div class="info-item">
                <div class="info-label">Normal Files</div>
                <div class="info-value">${this.currentCase.file_counts.normal}</div>
            </div>
            <div class="info-item">
                <div class="info-label">Hidden Files</div>
                <div class="info-value">${this.currentCase.file_counts.hidden}</div>
            </div>
            <div class="info-item">
                <div class="info-label">Deleted Files</div>
                <div class="info-value">${this.currentCase.file_counts.deleted}</div>
            </div>
            <div class="info-item">
                <div class="info-label">Recovered Files</div>
                <div class="info-value">${this.currentCase.file_counts.recovered}</div>
            </div>
        `;

        // Load artifacts tab by default
        this.loadArtifacts(this.currentCase.case_id);
    }

    createArtifactCategory(type, artifacts) {
        const categoryDiv = document.createElement('div');
        categoryDiv.className = 'artifact-category';
        
        const typeNames = {
            browser: 'Browser Artifacts',
            chat: 'Chat Messages',
            email: 'Email Files',
            cloud: 'Cloud Sync',
            executables: 'Executables',
            network: 'Network Traces',
            sensitive: 'Sensitive Data',
            timeline: 'Timeline Data'
        };

        const typeIcons = {
            browser: 'fas fa-globe',
            chat: 'fas fa-comments',
            email: 'fas fa-envelope',
            cloud: 'fas fa-cloud',
            executables: 'fas fa-cog',
            network: 'fas fa-network-wired',
            sensitive: 'fas fa-lock',
            timeline: 'fas fa-clock'
        };

        categoryDiv.innerHTML = `
            <div class="artifact-category-header" onclick="app.browseFolder('${this.currentCase.case_id}/artifacts/${type}')">
                <div class="artifact-category-title">
                    <i class="${typeIcons[type]}"></i>
                    ${typeNames[type]}
                </div>
                <div class="artifact-category-count">${artifacts.length}</div>
            </div>
            <div class="artifact-files">
                ${artifacts.slice(0, 10).map(artifact => `
                    <div class="artifact-file" onclick="app.viewFile('${this.currentCase.case_id}', '${artifact.path}')">
                        <div class="artifact-file-name">${artifact.name}</div>
                        <div class="artifact-file-size">${this.formatFileSize(artifact.size)}</div>
                    </div>
                `).join('')}
                ${artifacts.length > 10 ? `<div class="text-center text-muted">... and ${artifacts.length - 10} more files</div>` : ''}
            </div>
        `;

        return categoryDiv;
    }

    async browseFolder(path) {
        try {
            this.showLoading();
            const response = await fetch(`/api/browse/${path}`);
            const data = await response.json();

            if (data.success) {
                this.showBrowseModal(path, data.items);
            } else {
                this.showError('Failed to browse folder: ' + data.error);
            }
        } catch (error) {
            this.showError('Error browsing folder: ' + error.message);
        } finally {
            this.hideLoading();
        }
    }

    showBrowseModal(title, items) {
        document.getElementById('browseModalTitle').textContent = title;
        const body = document.getElementById('browseModalBody');
        body.innerHTML = '';

        items.forEach(item => {
            const itemDiv = document.createElement('div');
            itemDiv.className = 'browse-item';
            itemDiv.innerHTML = `
                <i class="fas ${item.type === 'directory' ? 'fa-folder' : 'fa-file-alt'}"></i>
                <span>${item.name}</span>
            `;
            if (item.type === 'directory') {
                itemDiv.addEventListener('click', () => this.browseFolder(item.path));
            } else {
                itemDiv.addEventListener('click', () => this.viewFile(this.currentCase.case_id, item.path));
            }
            body.appendChild(itemDiv);
        });

        document.getElementById('browseModal').classList.add('active');
    }

    closeBrowseModal() {
        document.getElementById('browseModal').classList.remove('active');
    }

    deleteCase(caseId, caseName) {
        this.caseToDelete = caseId;
        document.getElementById('deleteCaseName').textContent = caseName;
        document.getElementById('deleteModal').classList.add('active');
    }

    closeDeleteModal() {
        document.getElementById('deleteModal').classList.remove('active');
        this.caseToDelete = null;
    }

    async confirmDelete() {
        if (!this.caseToDelete) return;

        try {
            this.showLoading();
            const response = await fetch(`/api/cases/${this.caseToDelete}`, {
                method: 'DELETE'
            });
            const data = await response.json();
            
            if (data.success) {
                this.showSuccess(data.message);
                this.closeDeleteModal();
                // Refresh the cases list
                this.loadCases();
            } else {
                this.showError('Failed to delete case: ' + data.error);
            }
        } catch (error) {
            this.showError('Error deleting case: ' + error.message);
        } finally {
            this.hideLoading();
        }
    }

    renderTimeline(timelineData) {
        const container = document.getElementById('timelineContainer');
        container.innerHTML = '';

        if (timelineData.length === 0) {
            container.innerHTML = '<div class="text-center text-muted">No timeline data available</div>';
            return;
        }

        timelineData.slice(0, 100).forEach(item => {
            const timelineItem = document.createElement('div');
            timelineItem.className = 'timeline-item';
            timelineItem.innerHTML = `
                <div class="timeline-content">
                    <div class="timeline-path">${item.path}</div>
                    <div class="timeline-dates">
                        Created: ${new Date(item.created).toLocaleString()} | 
                        Modified: ${new Date(item.modified).toLocaleString()}
                    </div>
                </div>
            `;
            container.appendChild(timelineItem);
        });
    }

    renderFileList(container, files, type) {
        container.innerHTML = '';

        if (files.length === 0) {
            container.innerHTML = `<div class="text-center text-muted">No ${type} files found</div>`;
            return;
        }

        files.forEach(file => {
            const fileItem = document.createElement('div');
            fileItem.className = 'file-item';
            fileItem.innerHTML = `
                <div class="file-name">${file}</div>
                <div class="file-actions">
                    <button class="file-action" onclick="app.viewFile('${this.currentCase.case_id}', '${file}')">
                        <i class="fas fa-eye"></i> View
                    </button>
                </div>
            `;
            container.appendChild(fileItem);
        });
    }

    async viewFile(caseId, filePath) {
        try {
            this.showLoading();
            const response = await fetch(`/api/cases/${caseId}/files/${filePath}`);
            const data = await response.json();
            
            if (data.success) {
                if (data.type === 'text') {
                    this.showModal(filePath, data.content);
                } else {
                    this.showModal(filePath, `Binary file (${this.formatFileSize(data.size)})\n\nThis file cannot be displayed as text.`);
                }
            } else {
                this.showError('Failed to load file content');
            }
        } catch (error) {
            this.showError('Error loading file: ' + error.message);
        } finally {
            this.hideLoading();
        }
    }

    showModal(title, content) {
        document.getElementById('modalTitle').textContent = title;
        document.getElementById('modalContent').textContent = content;
        document.getElementById('fileModal').classList.add('active');
    }

    closeModal() {
        document.getElementById('fileModal').classList.remove('active');
    }

    async runExtraction() {
        const formData = new FormData(document.getElementById('extractionForm'));
        const data = {
            case_id: formData.get('caseId'),
            image_path: formData.get('imagePath')
        };

        try {
            this.showLoading();
            const response = await fetch('/api/run-extraction', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(data)
            });
            
            const result = await response.json();
            
            if (result.success) {
                this.showSuccess('Extraction completed successfully!');
                setTimeout(() => {
                    this.loadCases();
                    this.showPage('cases');
                }, 2000);
            } else {
                this.showError('Extraction failed: ' + result.error);
            }
        } catch (error) {
            this.showError('Error running extraction: ' + error.message);
        } finally {
            this.hideLoading();
        }
    }


    showLoading() {
        document.getElementById('loadingOverlay').classList.add('active');
    }

    hideLoading() {
        document.getElementById('loadingOverlay').classList.remove('active');
    }

    showError(message) {
        this.showNotification('error', 'Error', message);
    }

    showSuccess(message) {
        this.showNotification('success', 'Success', message);
    }

    showNotification(type, title, message) {
        const container = document.getElementById('notificationContainer');
        const notification = document.createElement('div');
        notification.className = `notification ${type}`;
        
        const icons = {
            success: 'fas fa-check-circle',
            error: 'fas fa-exclamation-circle',
            warning: 'fas fa-exclamation-triangle',
            info: 'fas fa-info-circle'
        };
        
        notification.innerHTML = `
            <div class="notification-content">
                <i class="notification-icon ${icons[type]}"></i>
                <div class="notification-message">
                    <strong>${title}</strong><br>
                    ${message}
                </div>
                <button class="notification-close" onclick="this.parentElement.parentElement.remove()">
                    <i class="fas fa-times"></i>
                </button>
            </div>
        `;
        
        container.appendChild(notification);
        
        // Auto-remove after 5 seconds
        setTimeout(() => {
            if (notification.parentElement) {
                notification.remove();
            }
        }, 5000);
    }

    formatFileSize(bytes) {
        if (bytes === 0) return '0 Bytes';
        const k = 1024;
        const sizes = ['Bytes', 'KB', 'MB', 'GB'];
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
    }
}

// Initialize the app when the DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    window.app = new ForensicApp();
});