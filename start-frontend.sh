#!/bin/bash

# Start Frontend Development Server Script

echo "Starting API Documentation Q&A Frontend..."

# Navigate to frontend directory
cd "$(dirname "$0")/frontend"

# Check if node_modules exists
if [ ! -d "node_modules" ]; then
    echo "Installing dependencies..."
    npm install
fi

# Start the development server
echo "Starting Vite development server on http://localhost:3000"
echo ""
npm run dev
