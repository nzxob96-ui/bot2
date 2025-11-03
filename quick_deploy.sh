#!/bin/bash

# Quick Discord Bot Deployment Script
echo "🚀 Discord Bot Quick Deployment"
echo "================================="

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if running as root
if [ "$EUID" -ne 0 ]; then
    print_error "Please run as root (use sudo)"
    exit 1
fi

print_status "Starting Discord Bot deployment..."

# Update system
print_status "Updating system packages..."
apt update -y
apt upgrade -y

# Install required packages
print_status "Installing Python and dependencies..."
apt install -y python3 python3-pip python3-venv curl wget

# Create bot directory
print_status "Creating bot directory..."
mkdir -p /opt/discord-bot
cd /opt/discord-bot

# Create virtual environment
print_status "Setting up Python virtual environment..."
python3 -m venv bot-env
source bot-env/bin/activate

# Install Python dependencies
print_status "Installing Python dependencies..."
pip install --upgrade pip
pip install discord.py>=2.3.2
pip install requests>=2.31.0
pip install aiohttp>=3.9.0
pip install python-dotenv>=1.0.0

# Create environment file
print_status "Creating environment configuration..."
cat > .env << 'EOF'
DISCORD_BOT_TOKEN=MTQyNzYwNTQ0MTQ5NTY5NTQyMA.G5oSPQ.nTD3yoDo-XgOhnZI5GH9F1COAPFtXiRKsVM_B8
ADMIN_ROLE_ID=0
BOT_PREFIX=!
BOT_STATUS=!help | Spotify Cookie Checker
EOF

# Create systemd service
print_status "Creating systemd service..."
cat > /etc/systemd/system/discord-bot.service << 'EOF'
[Unit]
Description=Discord Spotify Cookie Checker Bot
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=/opt/discord-bot
Environment=PATH=/opt/discord-bot/bot-env/bin
ExecStart=/opt/discord-bot/bot-env/bin/python bot.py
Restart=always
RestartSec=10
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
EOF

# Set permissions
print_status "Setting permissions..."
chmod +x bot.py 2>/dev/null || true
chmod 600 .env
chown -R root:root /opt/discord-bot

# Enable and start service
print_status "Enabling and starting Discord bot service..."
systemctl daemon-reload
systemctl enable discord-bot

print_status "Starting Discord bot..."
systemctl start discord-bot

# Wait a moment for the service to start
sleep 3

# Check service status
print_status "Checking service status..."
if systemctl is-active --quiet discord-bot; then
    print_success "Discord bot is running successfully!"
    print_status "Service status:"
    systemctl status discord-bot --no-pager -l
else
    print_error "Discord bot failed to start!"
    print_status "Checking logs..."
    journalctl -u discord-bot --no-pager -l
fi

echo ""
echo "================================="
print_success "Deployment completed!"
echo ""
print_status "Useful commands:"
echo "  • Check status: systemctl status discord-bot"
echo "  • View logs: journalctl -u discord-bot -f"
echo "  • Restart: systemctl restart discord-bot"
echo "  • Stop: systemctl stop discord-bot"
echo ""
print_warning "Remember to upload your bot.py file to /opt/discord-bot/"
print_status "Bot features: Spotify cookie validation, bulk checking, interactive UI"

