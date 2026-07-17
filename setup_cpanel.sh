#!/bin/bash
# =============================================================================
# GrowthOS cPanel Setup Script
# =============================================================================
# This script helps deploy GrowthOS on cPanel with Python support.
#
# Usage:
#   1. Upload the application files to your cPanel account
#   2. Navigate to the directory via SSH or cPanel Terminal
#   3. Run: bash setup_cpanel.sh
# =============================================================================

set -e

echo "=============================================="
echo "  GrowthOS cPanel Setup"
echo "=============================================="

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Get current directory
APP_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$APP_DIR"

echo -e "${YELLOW}Application directory: $APP_DIR${NC}"

# Check if we're on cPanel
if [ ! -f "/usr/local/cpanel/Cpanel/Apache.pm" ]; then
    echo -e "${RED}Warning: This doesn't appear to be a cPanel server.${NC}"
    echo "This script is designed for cPanel with Python support."
fi

# Create virtual environment
echo ""
echo -e "${YELLOW}Creating virtual environment...${NC}"
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo -e "${GREEN}Virtual environment created.${NC}"
else
    echo -e "${GREEN}Virtual environment already exists.${NC}"
fi

# Activate virtual environment
source venv/bin/activate

# Upgrade pip
echo ""
echo -e "${YELLOW}Upgrading pip...${NC}"
pip install --upgrade pip

# Install dependencies
echo ""
echo -e "${YELLOW}Installing Python dependencies...${NC}"
pip install -r requirements.txt

# Create necessary directories
echo ""
echo -e "${YELLOW}Creating directories...${NC}"
mkdir -p logs
mkdir -p tmp
chmod 755 logs tmp

# Set permissions
echo ""
echo -e "${YELLOW}Setting permissions...${NC}"
chmod 755 passenger_wsgi.py
chmod 644 .htaccess
chmod 600 .env

# Create .env from example if it doesn't exist
if [ ! -f ".env" ]; then
    if [ -f ".env.example" ]; then
        cp .env.example .env
        echo -e "${GREEN}.env file created from example.${NC}"
        echo -e "${YELLOW}Please edit .env and configure your settings.${NC}"
    fi
fi

echo ""
echo "=============================================="
echo -e "${GREEN}Setup Complete!${NC}"
echo "=============================================="
echo ""
echo "Next steps:"
echo "1. Edit the .env file with your configuration:"
echo "   - Set DB_HOST, DB_PORT, DB_NAME for MySQL"
echo "   - Configure SMTP settings"
echo "   - Set OLLAMA_URL for AI"
echo ""
echo "2. In cPanel, go to Setup Python App:"
echo "   - Set the app root to: $APP_DIR"
echo "   - Set the app startup file to: passenger_wsgi.py"
echo "   - Set the app entry point to: application"
echo ""
echo "3. Or use the virtual environment directly:"
echo "   source venv/bin/activate"
echo "   python run.py"
echo ""
echo -e "${GREEN}Default login: admin / admin123${NC}"
echo ""
