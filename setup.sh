#!/bin/bash
# Setup script for Tableau Lineage Extractor

set -e

echo "🚀 Setting up Tableau Lineage Extractor..."

# Check if uv is installed
if ! command -v uv &> /dev/null; then
    echo "📦 Installing uv..."
    curl -LsSf https://astral.sh/uv/install.sh | sh
    export PATH="$HOME/.cargo/bin:$PATH"
fi

echo "✓ uv is installed"

# Create virtual environment with uv
echo "🐍 Creating virtual environment..."
uv venv

# Activate virtual environment
echo "✓ Virtual environment created"
echo ""
echo "To activate the virtual environment, run:"
echo "  source .venv/bin/activate"
echo ""

# Install dependencies
echo "📦 Installing dependencies..."
source .venv/bin/activate
uv pip install -e ".[dev]"

echo ""
echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "  1. source .venv/bin/activate"
echo "  2. tableau-lineage --help"
echo "  3. Test with your flow file:"
echo "     tableau-lineage analyze '220406_Flow_HR_Contract_HR_Statistics_DEV copy/flow'"
