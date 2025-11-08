# NX Code Generator - Web UI

A modern, responsive web interface for generating C# NX Open validation code from natural language rules.

## Features

- 📤 **Drag & Drop File Upload** - Easy file upload with visual feedback
- ✍️ **Text Input** - Type or paste rules directly
- ⚡ **Real-time Status** - Live progress tracking with auto-refresh
- 📊 **Code Preview** - Syntax-highlighted code display
- 💾 **One-Click Download** - Download generated C# files
- 📋 **Jobs History** - View and reload previous generations
- 📱 **Responsive Design** - Works on desktop, tablet, and mobile
- 🎨 **Modern UI** - Clean, intuitive interface

## Tech Stack

- **HTML5** - Semantic markup
- **CSS3** - Modern styling with CSS Variables, Grid, Flexbox
- **Vanilla JavaScript** - No frameworks, pure ES6+
- **FastAPI** - Backend API server
- **Jinja2** - Template rendering

## File Structure

```
apps/ui/
├── static/
│   ├── css/
│   │   └── styles.css      # All styles
│   └── js/
│       └── app.js          # Application logic
└── templates/
    └── index.html          # Main page template
```

## How It Works

1. **Frontend** serves HTML/CSS/JS from FastAPI static files
2. **JavaScript** makes API calls to FastAPI backend
3. **FastAPI** runs LangGraph agents to generate code
4. **Results** are displayed in real-time with polling
5. **Download** fetches the generated C# file

## Development

### Local Development
```bash
# From project root
python3 run.py

# UI available at http://localhost:8000
```

### Customization

**Change Theme Colors** - Edit CSS variables in `styles.css`:
```css
:root {
    --primary-color: #2563eb;  /* Change primary color */
    --success-color: #10b981;  /* Change success color */
}
```

**Modify Polling Interval** - Edit `app.js`:
```javascript
// Change from 2 seconds to 5 seconds
setInterval(async () => {
    // ... status check
}, 5000);
```

**Add Custom Features** - Extend the UI by:
1. Add HTML elements in `index.html`
2. Style them in `styles.css`
3. Add logic in `app.js`

## Browser Support

- Chrome/Edge 90+
- Firefox 88+
- Safari 14+
- Any modern browser with ES6+ support

## License

MIT License - Part of NX Code Generator project
