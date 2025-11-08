#!/usr/bin/env python3
"""Simple script to run the NX Code Generator API."""

import sys
import os
from pathlib import Path

# Add project root to path FIRST
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(project_root / "apps" / "agent" / "src"))
sys.path.insert(0, str(project_root / "apps" / "api" / "src"))
sys.path.insert(0, str(project_root / "packages" / "shared" / "src"))

# Set PYTHONPATH environment variable
os.environ['PYTHONPATH'] = os.pathsep.join([
    str(project_root),
    str(project_root / "apps" / "agent" / "src"),
    str(project_root / "apps" / "api" / "src"),
    str(project_root / "packages" / "shared" / "src"),
])

# Load environment variables
from dotenv import load_dotenv
load_dotenv()

# Check for OpenAI API key
if not os.getenv("OPENAI_API_KEY") or os.getenv("OPENAI_API_KEY") == "your_openai_api_key_here":
    print("❌ ERROR: Please set your OPENAI_API_KEY in the .env file")
    print("\nSteps:")
    print("1. Edit .env file")
    print("2. Replace 'your_openai_api_key_here' with your actual OpenAI API key")
    print("3. Get your API key from: https://platform.openai.com/api-keys")
    sys.exit(1)

print("✅ Environment loaded successfully")
print(f"📍 Project root: {project_root}")

# Import and run the FastAPI app
print("\n🚀 Starting NX Code Generator API...")
print("📡 API will be available at: http://localhost:8000")
print("📚 API docs will be at: http://localhost:8000/docs")
print("\nPress CTRL+C to stop the server\n")

import uvicorn
from main import app

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=False)
