#!/bin/bash
echo "Starting Docs Packer Web..."
cd backend

# Production mode с uvicorn
python3 -m uvicorn main:app --host 0.0.0.0 --port 8000 --workers 2
