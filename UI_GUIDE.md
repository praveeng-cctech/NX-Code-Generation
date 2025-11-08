# Web UI Guide

## Starting the Application

### Quick Start (Linux/Mac)
```bash
cd /mnt/d/nx-code-generator
./start.sh
```

### Manual Start (All Platforms)
```bash
cd /mnt/d/nx-code-generator

# Install dependencies (first time only)
pip3 install -r requirements.txt

# Start the server
python3 run.py
```

The server will start at: **http://localhost:8000**

## Using the Web Interface

### 1. Home Page
When you open http://localhost:8000, you'll see the NX Code Generator interface with:
- **Upload File** or **Enter Text** tabs
- **Generate C# Code** button
- **Recent Jobs** section

### 2. Input Methods

#### Method A: Upload a File
1. Click the **Upload File** tab (default)
2. Either:
   - Drag and drop a `.txt` or `.md` file into the upload area
   - Click **Browse Files** and select your file
3. You'll see the file name and size displayed
4. Click **Generate C# Code**

#### Method B: Enter Text Directly
1. Click the **Enter Text** tab
2. Type or paste your validation rules into the text area
3. One rule per line, like:
   ```
   All holes must have a minimum diameter of 5mm
   Wall thickness must be at least 3mm
   All parts must have a material assigned
   ```
4. Click **Generate C# Code**

### 3. Monitoring Progress

Once you click "Generate C# Code", you'll see:
- A **Processing Status** section with:
  - Spinning loader animation
  - Current status (Initializing → Processing → Completed)
  - Job ID and timestamp
  - Progress bar

The page automatically checks the status every 2 seconds and updates in real-time.

### 4. Viewing Results

When generation completes, you'll see:
- **Class Name**: The generated C# class name
- **Methods**: Number of methods in the code
- **Lines**: Total lines of code
- **Code Preview**: Scrollable preview of the generated C# code
- **Copy Button**: Copy code to clipboard (shows "✅ Copied!" on success)
- **Download Button**: Downloads the `.cs` file with the class name
- **Generate New Code**: Start over with new rules

### 5. Recent Jobs

The bottom section shows your last 10 jobs:
- Job ID (shortened)
- Creation timestamp
- Status badge (completed/processing/failed)
- Click any job to load its results (if completed)

### 6. Error Handling

If something goes wrong:
- An error message will be displayed
- Click **Try Again** to return to the input form
- Check the browser console (F12) for detailed error logs

## Features

### Real-time Status Updates
- Automatic polling every 2 seconds
- Live progress bar
- Status indicators

### Jobs History
- View all previous jobs
- Click to reload completed jobs
- Auto-refresh every 10 seconds

### Code Preview & Download
- Syntax-highlighted code preview
- One-click copy to clipboard
- Download as `.cs` file with proper naming

### Responsive Design
- Works on desktop, tablet, and mobile
- Clean, modern interface
- Smooth animations and transitions

## Keyboard Shortcuts

- **Tab**: Switch between upload/text input
- **Ctrl/Cmd + V**: Paste in text area
- **Ctrl/Cmd + C**: Copy code (when preview is focused)

## Tips

1. **For Best Results**:
   - Write clear, specific rules
   - One rule per line
   - Use complete sentences
   - Be specific about measurements and constraints

2. **Example Rules**:
   ```
   All holes must have a minimum diameter of 5mm
   All edges must have a fillet radius of at least 2mm
   Material density must be specified and greater than 0
   Wall thickness must be at least 3mm for all solid bodies
   All features must have unique names
   ```

3. **Generation Time**:
   - Simple rules: 20-30 seconds
   - Complex rules: 45-60 seconds
   - Multiple rules: May take longer

4. **Browser Compatibility**:
   - Chrome/Edge (Recommended)
   - Firefox
   - Safari
   - Any modern browser with JavaScript enabled

## Troubleshooting

### UI doesn't load
- Check the server is running: http://localhost:8000/api should return JSON
- Clear browser cache (Ctrl+Shift+Del)
- Try a different browser

### Generate button is disabled
- Make sure you've either uploaded a file OR entered text
- Check that the file is .txt or .md format
- Ensure text area is not empty

### Status stuck on "Processing"
- Wait up to 2 minutes (complex rules take time)
- Check browser console for errors (F12)
- Refresh the page and check Recent Jobs

### Download doesn't work
- Make sure the job is completed
- Check browser's download settings
- Try the Copy button instead

### Jobs not showing
- Refresh the page
- Check if server has restarted (jobs are in-memory)
- Look at browser console for API errors

## API Access

If you prefer programmatic access:

**API Documentation**: http://localhost:8000/docs

**Example API Call**:
```bash
curl -X POST "http://localhost:8000/upload" \
  -F "file=@examples/sample_rules.txt"
```

## Screenshots

The UI includes:
- 🔧 Header with title and description
- 📝 Input section with tabs
- ⚙️ Real-time status monitoring
- ✅ Results with code preview
- 📋 Jobs history
- ❌ Error handling

## Advanced Usage

### Multiple Jobs
You can generate multiple codes in parallel:
1. Open multiple browser tabs
2. Each tab can have its own job running
3. All jobs appear in Recent Jobs section

### Long-term Storage
Note: Jobs are stored in memory and will be lost when the server restarts.
For production use, consider implementing database storage.

## Support

If you encounter issues:
1. Check QUICKSTART.md for setup issues
2. Check server logs in the terminal
3. Verify your OpenAI API key is valid
4. Check you have sufficient API credits
