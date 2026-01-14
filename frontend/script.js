// API Base URL
const API_BASE = '/api';

// DOM Elements - Navigation
const navLinks = document.querySelectorAll('.nav-link');
const pages = document.querySelectorAll('.page');
const refreshBtn = document.getElementById('refreshBtn');

// Dashboard elements
const totalDetectionsEl = document.getElementById('totalDetections');
const todayDetectionsEl = document.getElementById('todayDetections');
const recentDetectionsEl = document.getElementById('recentDetections');
const recentList = document.getElementById('recentList');
let detectionsChart = null;

// Upload elements
const dropZone = document.getElementById('dropZone');
const fileInput = document.getElementById('fileInput');
const browseBtn = document.getElementById('browseBtn');
const preview = document.getElementById('preview');
const previewImage = document.getElementById('previewImage');
const uploadBtn = document.getElementById('uploadBtn');
const resultsSection = document.getElementById('resultsSection');
const detectedPlates = document.getElementById('detectedPlates');

// History elements
const historyTableBody = document.getElementById('historyTableBody');
const updateFileInput = document.getElementById('updateFileInput');

let selectedFile = null;
let currentUpdateId = null;
let allDetections = [];

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    loadData();
    initChart();
    initUploadListeners();
});

// Initialize upload page event listeners
function initUploadListeners() {
    if (!browseBtn || !fileInput || !dropZone || !uploadBtn) return;
    
    // Browse button click
    browseBtn.addEventListener('click', (e) => {
        e.preventDefault();
        e.stopPropagation();
        fileInput.click();
    });

    // File input change
    fileInput.addEventListener('change', (e) => {
        handleFile(e.target.files[0]);
    });

    // Drag and drop handlers
    dropZone.addEventListener('dragover', (e) => {
        e.preventDefault();
        dropZone.classList.add('drag-over');
    });

    dropZone.addEventListener('dragleave', () => {
        dropZone.classList.remove('drag-over');
    });

    dropZone.addEventListener('drop', (e) => {
        e.preventDefault();
        dropZone.classList.remove('drag-over');
        const file = e.dataTransfer.files[0];
        handleFile(file);
    });

    // Click on drop zone
    dropZone.addEventListener('click', (e) => {
        if (!e.target.closest('button')) {
            fileInput.click();
        }
    });

    // Upload and detect
    uploadBtn.addEventListener('click', async () => {
        if (!selectedFile) return;
        
        uploadBtn.disabled = true;
        uploadBtn.textContent = 'Processing...';
        
        try {
            const formData = new FormData();
            formData.append('image', selectedFile);
            
            const response = await fetch(`${API_BASE}/upload-image`, {
                method: 'POST',
                body: formData
            });
            
            const data = await response.json();
            
            if (response.ok) {
                displayResults(data.plates);
                loadData(); // Refresh dashboard data
            } else {
                alert(`Error: ${data.error}`);
            }
        } catch (error) {
            alert(`Upload failed: ${error.message}`);
        } finally {
            uploadBtn.disabled = false;
            uploadBtn.textContent = 'Upload & Detect';
        }
    });
}

// Navigation
navLinks.forEach(link => {
    link.addEventListener('click', (e) => {
        e.preventDefault();
        const targetPage = link.dataset.page;
        
        // Update active nav link
        navLinks.forEach(l => l.classList.remove('active'));
        link.classList.add('active');
        
        // Show target page
        pages.forEach(p => p.classList.remove('active'));
        document.getElementById(`${targetPage}Page`).classList.add('active');
        
        // Load data for history page
        if (targetPage === 'history') {
            loadHistoryTable();
        }
    });
});

// Refresh button
refreshBtn.addEventListener('click', () => {
    loadData();
});

// Load all data
async function loadData() {
    try {
        const response = await fetch(`${API_BASE}/detections`);
        const data = await response.json();
        
        if (response.ok && data.detections) {
            allDetections = data.detections;
            updateDashboardStats(data.detections);
            updateChart(data.detections);
            updateRecentList(data.detections);
        }
    } catch (error) {
        console.error('Failed to load data:', error);
    }
}

// Update dashboard statistics
function updateDashboardStats(detections) {
    const total = detections.length;
    
    // Count today's detections
    const today = new Date();
    today.setHours(0, 0, 0, 0);
    const todayCount = detections.filter(det => {
        const detDate = new Date(det.timestamp);
        return detDate >= today;
    }).length;
    
    // Count last 24 hours
    const last24Hours = new Date(Date.now() - 24 * 60 * 60 * 1000);
    const recent24Count = detections.filter(det => {
        const detDate = new Date(det.timestamp);
        return detDate >= last24Hours;
    }).length;
    
    totalDetectionsEl.textContent = total;
    todayDetectionsEl.textContent = todayCount;
    recentDetectionsEl.textContent = recent24Count;
}

// Initialize Chart.js
function initChart() {
    const ctx = document.getElementById('detectionsChart');
    if (!ctx) return;
    
    detectionsChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: [],
            datasets: [{
                label: 'Detections',
                data: [],
                borderColor: '#667eea',
                backgroundColor: 'rgba(102, 126, 234, 0.1)',
                tension: 0.4,
                fill: true,
                pointRadius: 5,
                pointHoverRadius: 7
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            plugins: {
                legend: {
                    display: false
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    ticks: {
                        stepSize: 1
                    }
                }
            }
        }
    });
}

// Update chart with detection data
function updateChart(detections) {
    if (!detectionsChart) return;
    
    // Get last 7 days
    const days = [];
    const counts = [];
    
    for (let i = 6; i >= 0; i--) {
        const date = new Date();
        date.setDate(date.getDate() - i);
        date.setHours(0, 0, 0, 0);
        
        const nextDate = new Date(date);
        nextDate.setDate(nextDate.getDate() + 1);
        
        const dayLabel = date.toLocaleDateString('en-US', { month: 'short', day: 'numeric' });
        const count = detections.filter(det => {
            const detDate = new Date(det.timestamp);
            return detDate >= date && detDate < nextDate;
        }).length;
        
        days.push(dayLabel);
        counts.push(count);
    }
    
    detectionsChart.data.labels = days;
    detectionsChart.data.datasets[0].data = counts;
    detectionsChart.update();
}

// Update recent detections list
function updateRecentList(detections) {
    if (!recentList) return;
    
    const recent = detections.slice(0, 5);
    
    if (recent.length === 0) {
        recentList.innerHTML = '<p class="loading-text">No detections yet</p>';
        return;
    }
    
    recentList.innerHTML = recent.map(det => {
        const time = new Date(det.timestamp).toLocaleString();
        return `
            <div class="recent-item">
                <span class="recent-plate">${det.plate_number}</span>
                <span class="recent-time">${time}</span>
            </div>
        `;
    }).join('');
}

// ==================== UPLOAD PAGE ====================

// Handle file selection
function handleFile(file) {
    if (!file) return;
    
    // Validate file type
    const validTypes = ['image/jpeg', 'image/jpg', 'image/png'];
    if (!validTypes.includes(file.type)) {
        alert('Please upload a valid image file (JPG, JPEG, or PNG)');
        return;
    }
    
    selectedFile = file;
    
    // Show preview
    const reader = new FileReader();
    reader.onload = (e) => {
        previewImage.src = e.target.result;
        dropZone.classList.add('hidden');
        preview.classList.remove('hidden');
    };
    reader.readAsDataURL(file);
}

// Upload and detect
uploadBtn.addEventListener('click', async () => {
    if (!selectedFile) return;
    
    uploadBtn.disabled = true;
    uploadBtn.textContent = 'Processing...';
    
    try {
        const formData = new FormData();
        formData.append('image', selectedFile);
        
        const response = await fetch(`${API_BASE}/upload-image`, {
            method: 'POST',
            body: formData
        });
        
        const data = await response.json();
        
        if (response.ok) {
            displayResults(data.plates);
            loadData(); // Refresh dashboard data
        } else {
            alert(`Error: ${data.error}`);
        }
    } catch (error) {
        alert(`Upload failed: ${error.message}`);
    } finally {
        uploadBtn.disabled = false;
        uploadBtn.textContent = 'Upload & Detect';
    }
});

// Display detected plates
function displayResults(plates) {
    if (!plates || plates.length === 0) {
        detectedPlates.innerHTML = '<p class="error-text">No plates detected</p>';
                </td>
            </tr>
        `;
    }).join('');
}

// Event delegation for history table buttons
document.addEventListener('click', (e) => {
    // Handle delete button
    if (e.target.classList.contains('btn-delete')) {
        const id = e.target.dataset.id;
        if (id) deleteDetection(id);
    }
    
    // Handle update button
    if (e.target.classList.contains('btn-update')) {
        const id = e.target.dataset.id;
        if (id) updateImage(id);
    }
});

// Delete detection
async function deleteDetection(id) {
    if (!confirm('Are you sure you want to delete this detection?')) {
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE}/detections/${id}`, {
            method: 'DELETE'
        });
        
        const data = await response.json();
        
        if (response.ok) {
            alert('Detection deleted successfully');
            loadHistory();
        } else {
            alert(`Error: ${data.error}`);
        }
    } catch (error) {
        alert(`Delete failed: ${error.message}`);
    }
}

// Update image
function updateImage(id) {
    currentUpdateId = id;
    updateFileInput.click();
}

// Handle update file selection
updateFileInput.addEventListener('change', async (e) => {
    const file = e.target.files[0];
    if (!file || !currentUpdateId) return;
    
    // Validate file type
    const validTData();
            loadHistoryTable['image/jpeg', 'image/jpg', 'image/png'];
    if (!validTypes.includes(file.type)) {
        alert('Please upload a valid image file (JPG, JPEG, or PNG)');
        return;
    }
    
    try {
        const formData = new FormData();
        formData.append('image', file);
        
        const response = await fetch(`${API_BASE}/detections/${currentUpdateId}/image`, {
            method: 'PUT',
            body: formData
        });
        
        const data = await response.json();
        
        if (response.ok) {
            alert(`Detection updated! New plate: ${data.plate_number}`);
            loadHistory();
        } else {
            alert(`Error: ${data.error}`);
        }
    } catch (error) {
        alert(`Update failed: ${error.message}`);
    } finally {
        currentUpdateId = null;
        updateFileInput.value = '';
    }
});
Data();
            loadHistoryTable