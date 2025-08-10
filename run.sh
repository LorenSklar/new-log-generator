#!/bin/bash

# Generic Log Entry Generator - Run Script
# Sets up virtual environment and runs the log entry generator
# 
# IMPORTANT: Always use this script to run the generator, as it ensures
# the working directory is set correctly for relative paths like "schemas/shopify.yaml"

set -e  # Exit on any error

# Get the directory where this script is located
# This ensures the working directory is always the project root,
# which is critical for relative paths like "schemas/shopify.yaml"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "🚀 Setting up Shopify API Log Entry Generator..."

# Check if Python 3 is available
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed or not in PATH"
    exit 1
fi

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "⬆️  Upgrading pip..."
pip install --upgrade pip

# Install requirements
echo "📥 Installing requirements..."
pip install -r requirements.txt

# Check if log_entry_generator.py exists
if [ ! -f "src/log_entry_generator.py" ]; then
    echo "❌ src/log_entry_generator.py not found"
    exit 1
fi

echo "✅ Setup complete! Running log generator..."
echo ""

# Run the log entry generator with any passed arguments
python src/log_entry_generator.py "$@" 