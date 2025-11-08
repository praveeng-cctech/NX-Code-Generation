#!/usr/bin/env python3
"""Run the NX Code Generator server with proper path configuration."""

import sys
import os
from pathlib import Path

# Get absolute paths
project_root = Path(__file__).parent.absolute()
agent_src = project_root / "apps" / "agent" / "src"
api_src = project_root / "apps" / "api" / "src"
shared_src = project_root / "packages" / "shared" / "src"

# Add to Python path (must be done BEFORE any imports)
for path in [str(agent_src), str(api_src), str(shared_src)]:
    if path not in sys.path:
        sys.path.insert(0, path)

print(f"Python paths configured:")
print(f"  - {agent_src}")
print(f"  - {api_src}")
print(f"  - {shared_src}")

# Load environment
from dotenv import load_dotenv
env_file = project_root / ".env"
load_dotenv(env_file)

# Check API key
api_key = os.getenv("OPENAI_API_KEY")
if not api_key or api_key == "your_openai_api_key_here":
    print("\n❌ ERROR: Please set your OPENAI_API_KEY in the .env file")
    print(f"   Edit: {env_file}")
    print("   Get your key from: https://platform.openai.com/api-keys")
    sys.exit(1)

print("✅ Environment loaded successfully")
print(f"✅ OpenAI API key configured")

# Change to API source directory for FastAPI
os.chdir(api_src)

# Now import FastAPI app
try:
    from main import app
    print("✅ FastAPI app loaded")
except ImportError as e:
    print(f"❌ Failed to import app: {e}")
    print("\nDebug info:")
    print(f"  Current dir: {os.getcwd()}")
    print(f"  Python path: {sys.path[:3]}")
    sys.exit(1)

# Start server
print("\n🚀 Starting NX Code Generator API...")
print("🌐 Web UI: http://localhost:8000")
print("📚 API Docs: http://localhost:8000/docs")
print("\nPress CTRL+C to stop\n")

import uvicorn
uvicorn.run(
    app,
    host="0.0.0.0",
    port=8000,
    log_level="info",
    access_log=True
)
