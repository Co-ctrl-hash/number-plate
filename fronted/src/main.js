import './style.css';
import { initDashboard } from './modules/dashboard.js';
import { initUpload } from './modules/upload.js';
import { initHistory } from './modules/history.js';
import { initNavigation } from './modules/navigation.js';

// Initialize app
document.addEventListener('DOMContentLoaded', () => {
  initNavigation();
  initDashboard();
  initUpload();
  initHistory();
});
