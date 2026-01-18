#!/bin/bash
# Start the Handwriting Recognition API server on macOS/Linux

echo "============================================================"
echo "  HANDWRITING RECOGNITION - ML BACKEND SERVER"
echo "============================================================"
echo

# Check if venv exists
if [ -d "venv" ]; then
    echo "Activating virtual environment..."
    source venv/bin/activate
else
    echo "Warning: Virtual environment not found."
    echo "Run: python -m venv venv && source venv/bin/activate && pip install -r requirements.txt"
    echo
fi

echo "Starting API server on http://localhost:5000"
echo "Press Ctrl+C to stop."
echo

cd src
python api.py --port 5000
