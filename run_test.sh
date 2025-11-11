#!/bin/bash
# Simple script to run the standalone test with venv activated

echo "🔧 Activating virtual environment..."
source venv/bin/activate

echo "✅ Virtual environment activated"
echo ""

echo "🚀 Running standalone agent test..."
python quick_test.py

echo ""
echo "✨ Done!"
