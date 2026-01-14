import { Chart } from 'chart.js/auto';

const API_BASE = '/api';
let detectionsChart = null;
let allDetections = [];

export function initDashboard() {
  loadData();
  initChart();
  
  // Refresh button
  const refreshBtn = document.getElementById('refreshBtn');
  if (refreshBtn) {
    refreshBtn.addEventListener('click', () => loadData());
  }
}

async function loadData() {
  try {
    const response = await fetch(`${API_BASE}/detections`);
    const data = await response.json();
    
    if (response.ok && data.detections) {
      allDetections = data.detections;
      updateDashboardStats(data.detections);
      updateChart(data.detections);
      updateRecentList(data.detections);
      
      // Dispatch event for history page
      window.dispatchEvent(new CustomEvent('detectionsLoaded', { detail: data.detections }));
    }
  } catch (error) {
    console.error('Failed to load data:', error);
  }
}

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
  
  const totalEl = document.getElementById('totalDetections');
  const todayEl = document.getElementById('todayDetections');
  const recentEl = document.getElementById('recentDetections');
  
  if (totalEl) totalEl.textContent = total;
  if (todayEl) todayEl.textContent = todayCount;
  if (recentEl) recentEl.textContent = recent24Count;
}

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

function updateRecentList(detections) {
  const recentList = document.getElementById('recentList');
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

export function refreshDashboard() {
  loadData();
}
