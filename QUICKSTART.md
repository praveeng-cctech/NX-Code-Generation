# Quick Start Guide

## Step 1: Install Dependencies

```bash
cd /mnt/d/nx-code-generator
pip3 install -r requirements.txt
```

## Step 2: Set Up API Key

1. Open the `.env` file in the root directory
2. Replace `your_openai_api_key_here` with your actual OpenAI API key
3. Get your API key from: https://platform.openai.com/api-keys

Example `.env` file:
```
OPENAI_API_KEY=sk-proj-xxxxxxxxxxxxx
```

## Step 3: Run the API Server

```bash
python3 run.py
```

The server will start at: http://localhost:8000

## Step 4: Use the Application

### Option A: Using the Web UI (Recommended)
Open your browser and go to: **http://localhost:8000**

You'll see a beautiful web interface where you can:
1. Upload a rules file or enter rules as text
2. Click "Generate C# Code"
3. Watch the progress in real-time
4. Download the generated C# file
5. View all your previous jobs

### Option B: Using the API Documentation
Go to: http://localhost:8000/docs

This will show the interactive API documentation where you can test all endpoints.

### Option C: Using curl (Advanced)

**Upload a rules file:**
```bash
curl -X POST "http://localhost:8000/upload" \
  -F "file=@examples/sample_rules.txt"
```

This will return a JSON response with a `job_id`:
```json
{
  "job_id": "abc-123-xyz",
  "status": "pending",
  "created_at": "2025-01-07T10:00:00",
  "code_available": false
}
```

**Check job status:**
```bash
curl "http://localhost:8000/status/abc-123-xyz"
```

**Download generated code (when status is "completed"):**
```bash
curl "http://localhost:8000/code/abc-123-xyz" -o Validator.cs
```

## Step 5: Use Generated Code in Siemens NX

1. Open Siemens NX
2. Go to **Tools → Journal → Play**
3. Select the downloaded `Validator.cs` file
4. Click **Run**

The validation will execute on your current CAD model and display results.

## Troubleshooting

**Import errors:**
```bash
# Make sure you're in the project root
cd /mnt/d/nx-code-generator

# Reinstall dependencies
pip3 install -r requirements.txt
```

**API key error:**
- Make sure you edited `.env` file
- Check that your OpenAI API key is valid
- Verify you have credits in your OpenAI account

**Port already in use:**
If port 8000 is already in use, edit `run.py` and change the port:
```python
uvicorn.run(app, host="0.0.0.0", port=8001, reload=False)  # Changed to 8001
```

## Example Workflow

1. Create a rules file `my_rules.txt`:
```
All holes must have a minimum diameter of 5mm
Wall thickness must be at least 3mm
All parts must have a material assigned
```

2. Upload and generate code:
```bash
curl -X POST "http://localhost:8000/upload" -F "file=@my_rules.txt"
# Returns: {"job_id": "abc-123", ...}
```

3. Wait for completion (usually 30-60 seconds):
```bash
curl "http://localhost:8000/status/abc-123"
# Check until status is "completed"
```

4. Download the C# code:
```bash
curl "http://localhost:8000/code/abc-123" -o MyValidator.cs
```

5. Run in Siemens NX and view validation results!
