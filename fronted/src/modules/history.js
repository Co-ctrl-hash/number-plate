import { refreshDashboard } from './dashboard.js';

const API_BASE = '/api';
let currentUpdateId = null;
let allDetections = [];

export function initHistory() {
  const updateFileInput = document.getElementById('updateFileInput');
  
  // Listen for detections loaded event
  window.addEventListener('detectionsLoaded', (e) => {
    allDetections = e.detail;
    loadHistoryTable();
  });
  
  // Listen for load history event
  window.addEventListener('loadHistory', () => {
    if (allDetections.length > 0) {
      loadHistoryTable();
    }
  });
  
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
  
  // Handle update file selection
  if (updateFileInput) {
    updateFileInput.addEventListener('change', async (e) => {
      const file = e.target.files[0];
      if (!file || !currentUpdateId) return;
      
      const validTypes = ['image/jpeg', 'image/jpg', 'image/png'];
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
          refreshDashboard();
          await loadDetections();
          loadHistoryTable();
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
  }
}

async function loadDetections() {
  try {
    const response = await fetch(`${API_BASE}/detections`);
    const data = await response.json();
    if (response.ok && data.detections) {
      allDetections = data.detections;
    }
  } catch (error) {
    console.error('Failed to load detections:', error);
  }
}

function loadHistoryTable() {
  const historyTableBody = document.getElementById('historyTableBody');
  if (!historyTableBody) return;
  
  if (!allDetections || allDetections.length === 0) {
    historyTableBody.innerHTML = '<tr><td colspan="4" class="loading-text">No detections yet</td></tr>';
    return;
  }
  
  historyTableBody.innerHTML = allDetections.map(det => {
    const time = new Date(det.timestamp).toLocaleString();
    return `
      <tr>
        <td><span class="plate-number">${det.plate_number}</span></td>
        <td>${det.source || 'image'}</td>
        <td>${time}</td>
        <td>
          <div class="action-buttons">
            <button class="btn-small btn-update" data-id="${det._id}">Update</button>
            <button class="btn-small btn-delete" data-id="${det._id}">Delete</button>
          </div>
        </td>
      </tr>
    `;
  }).join('');
}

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
      refreshDashboard();
      await loadDetections();
      loadHistoryTable();
    } else {
      alert(`Error: ${data.error}`);
    }
  } catch (error) {
    alert(`Delete failed: ${error.message}`);
  }
}

function updateImage(id) {
  currentUpdateId = id;
  const updateFileInput = document.getElementById('updateFileInput');
  if (updateFileInput) {
    updateFileInput.click();
  }
}
