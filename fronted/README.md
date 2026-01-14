# Number Plate Detection - Vite Frontend

Modern frontend built with Vite for the Number Plate Detection system.

## Features

- 📊 **Dashboard** - Real-time stats, charts, and analytics
- 📤 **Image Upload** - Drag-and-drop interface for detection
- 📋 **Detection History** - Full CRUD operations on detections
- 📈 **Chart.js Integration** - 7-day detection trends
- 🎨 **Modern UI** - Responsive design with dark sidebar

## Tech Stack

- **Vite** - Fast build tool and dev server
- **Vanilla JavaScript** - No frameworks, pure ES6 modules
- **Chart.js** - Data visualization
- **CSS Variables** - Modern theming system

## Development

### Prerequisites

- Node.js 16+ installed
- Flask backend running on `http://localhost:5000`

### Setup

```bash
# Install dependencies
npm install

# Start dev server
npm run dev
```

The dev server runs on `http://localhost:3000` and proxies API requests to Flask backend on port 5000.

### Build for Production

```bash
# Build optimized bundle
npm run build

# Preview production build
npm run preview
```

## Project Structure

```
fronted/
├── src/
│   ├── modules/
│   │   ├── dashboard.js    # Dashboard logic & charts
│   │   ├── upload.js       # Image upload functionality
│   │   ├── history.js      # Detection history CRUD
│   │   └── navigation.js   # Page navigation
│   ├── main.js            # App entry point
│   └── style.css          # Global styles
├── index.html             # HTML template
├── vite.config.js         # Vite configuration
└── package.json           # Dependencies
```

## API Integration

The frontend connects to Flask backend endpoints:

- `GET /api/detections` - Fetch detection history
- `POST /api/upload-image` - Upload image for detection
- `PUT /api/detections/:id/image` - Update detection
- `DELETE /api/detections/:id` - Delete detection

## Configuration

Vite proxy is configured in `vite.config.js`:

```javascript
proxy: {
  '/api': {
    target: 'http://localhost:5000',
    changeOrigin: true
  }
}
```

## Development Workflow

1. Start Flask backend: `python backend/app.py`
2. Start Vite dev server: `npm run dev`
3. Open `http://localhost:3000` in browser
4. Changes hot-reload automatically

## Notes

- All JavaScript uses ES6 modules
- Chart.js imported as ES module
- No build step needed for development
- Production build creates optimized bundle in `dist/`
