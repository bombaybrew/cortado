#!/bin/bash

# Cortado Project Start Script
# Initializes venv, installs dependencies and starts the FastAPI server

# Navigate to project root (in case script is run from elsewhere)
cd "$(dirname "$0")"

# 1. Create venv if not exists
if [ ! -d ".venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv .venv
fi

# 2. Activate venv
source .venv/bin/activate

# 3. Install requirements
if [ -f "app/requirements.txt" ]; then
    echo "Installing dependencies..."
    pip install --upgrade pip
    pip install -r app/requirements.txt
else
    echo "requirements.txt not found in app/ folder!"
    exit 1
fi

# 4. Start Server on Port 8500
echo "Starting Cortado server on http://localhost:8500..."
uvicorn app.main:app --host 0.0.0.0 --port 8500 --reload
