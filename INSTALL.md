# Installation Guide

## Prerequisites

- Python 3.11 or higher
- pip3 (Python package manager)
- OpenAI API key

## Step 1: Install Dependencies

Open a terminal/command prompt in the project directory and run:

```bash
cd D:\nx-code-generator
pip3 install -r requirements.txt
```

This will install all required packages:
- langgraph
- langchain
- langchain-openai
- fastapi
- uvicorn
- pydantic
- python-dotenv
- jinja2
- aiofiles
- etc.

## Step 2: Configure API Key

Your `.env` file already has your OpenAI API key configured. If you need to change it:

1. Open `.env` file in a text editor
2. Update the line: `OPENAI_API_KEY=your-key-here`
3. Save the file

## Step 3: Run the Server

```bash
python3 run_server.py
```

You should see:
```
✅ Environment loaded successfully
✅ OpenAI API key configured
✅ FastAPI app loaded

🚀 Starting NX Code Generator API...
🌐 Web UI: http://localhost:8000
📚 API Docs: http://localhost:8000/docs
```

## Step 4: Open the Web UI

Open your browser and go to: **http://localhost:8000**

## Troubleshooting

### ModuleNotFoundError

If you see errors like:
```
ModuleNotFoundError: No module named 'dotenv'
```

**Solution**: Install dependencies
```bash
pip3 install -r requirements.txt
```

### Permission Errors (Linux/Mac)

If you get permission errors:
```bash
pip3 install --user -r requirements.txt
```

### Port Already in Use

If port 8000 is already in use, edit `run_server.py` and change:
```python
port=8000  # Change to 8001 or another port
```

### Python Version

Check your Python version:
```bash
python3 --version
```

Should be 3.11 or higher. If not, install Python 3.11+.

## Verification

Once running, verify these URLs work:

1. **Web UI**: http://localhost:8000
2. **API Docs**: http://localhost:8000/docs
3. **API Health**: http://localhost:8000/api

All should load successfully!
