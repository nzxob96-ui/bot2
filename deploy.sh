#!/bin/bash

# Discord Bot Deployment Script
echo "🚀 Starting Discord Bot Deployment..."

# Update system packages
echo "📦 Updating system packages..."
apt update && apt upgrade -y

# Install Python and pip if not already installed
echo "🐍 Installing Python and pip..."
apt install -y python3 python3-pip python3-venv

# Create bot directory
echo "📁 Creating bot directory..."
mkdir -p /opt/discord-bot
cd /opt/discord-bot

# Create virtual environment
echo "🔧 Setting up virtual environment..."
python3 -m venv bot-env
source bot-env/bin/activate

# Install Python dependencies
echo "📚 Installing Python dependencies..."
pip install --upgrade pip
pip install discord.py>=2.3.2
pip install requests>=2.31.0
pip install aiohttp>=3.9.0
pip install python-dotenv>=1.0.0

# Create systemd service file
echo "⚙️ Creating systemd service..."
cat > /etc/systemd/system/discord-bot.service << EOF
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

[Install]
WantedBy=multi-user.target
EOF

# Create environment file
echo "🔐 Creating environment configuration..."
cat > .env << EOF
# Discord Bot Configuration
DISCORD_BOT_TOKEN=MTQyNzYwNTQ0MTQ5NTY5NTQyMA.G5oSPQ.nTD3yoDo-XgOhnZI5GH9F1COAPFtXiRKsVM_B8
ADMIN_ROLE_ID=0

# Bot Settings
BOT_PREFIX=!
BOT_STATUS=!help | Spotify Cookie Checker
EOF

# Set permissions
echo "🔒 Setting permissions..."
chmod +x bot.py
chmod 600 .env

# Enable and start the service
echo "🎯 Enabling and starting bot service..."
systemctl daemon-reload
systemctl enable discord-bot
systemctl start discord-bot

# Check service status
echo "📊 Checking service status..."
systemctl status discord-bot --no-pager

echo "✅ Deployment completed!"
echo "🔍 To check logs: journalctl -u discord-bot -f"
echo "🛑 To stop: systemctl stop discord-bot"
echo "🔄 To restart: systemctl restart discord-bot"

