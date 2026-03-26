#!/bin/bash
# Setup Cron Job for AI Employee
# This script configures automated task processing

set -e

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo "=========================================="
echo "AI Employee - Cron Setup"
echo "=========================================="

# Get the absolute path to the project directory
PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
echo "Project directory: $PROJECT_DIR"

# Python script path
PYTHON_SCRIPT="$PROJECT_DIR/scripts/run_ai_employee.py"

# Check if Python script exists
if [ ! -f "$PYTHON_SCRIPT" ]; then
    echo "Error: run_ai_employee.py not found at $PYTHON_SCRIPT"
    exit 1
fi

# Make script executable
chmod +x "$PYTHON_SCRIPT"

# Cron job command
CRON_CMD="*/5 * * * * cd $PROJECT_DIR && /usr/bin/python3 $PYTHON_SCRIPT --once >> $PROJECT_DIR/Logs/cron.log 2>&1"

echo ""
echo "Proposed cron job (runs every 5 minutes):"
echo "$CRON_CMD"
echo ""

# Check if cron job already exists
if crontab -l 2>/dev/null | grep -q "run_ai_employee.py"; then
    echo -e "${YELLOW}Warning: Cron job already exists${NC}"
    echo ""
    echo "Current crontab:"
    crontab -l | grep "run_ai_employee.py"
    echo ""
    read -p "Do you want to replace it? (y/n) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        echo "Setup cancelled"
        exit 0
    fi

    # Remove old cron job
    crontab -l | grep -v "run_ai_employee.py" | crontab -
    echo "Old cron job removed"
fi

# Add new cron job
(crontab -l 2>/dev/null; echo "$CRON_CMD") | crontab -

echo -e "${GREEN}✓ Cron job installed successfully${NC}"
echo ""
echo "The AI Employee will now run every 5 minutes"
echo ""
echo "Useful commands:"
echo "  View crontab:    crontab -l"
echo "  Remove crontab:  crontab -r"
echo "  View logs:       tail -f $PROJECT_DIR/Logs/cron.log"
echo ""
echo "To test manually:"
echo "  cd $PROJECT_DIR"
echo "  python3 scripts/run_ai_employee.py --once"
echo ""
echo "=========================================="
echo "Setup complete!"
echo "=========================================="
