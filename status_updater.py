"""
Status Updater for Discord Bot
This module updates the status.json file that the web status page reads from.
Can be used to upload to 000webhost via FTP.
"""

import json
import os
from datetime import datetime, timedelta
import ftplib
from typing import Optional

class StatusUpdater:
    def __init__(self, bot, ftp_config: Optional[dict] = None):
        self.bot = bot
        self.ftp_config = ftp_config
        self.start_time = datetime.utcnow()
        self.status_file = 'status.json'
    
    def get_uptime(self) -> str:
        """Calculate bot uptime"""
        uptime = datetime.utcnow() - self.start_time
        
        days = uptime.days
        hours, remainder = divmod(uptime.seconds, 3600)
        minutes, seconds = divmod(remainder, 60)
        
        if days > 0:
            return f"{days}d {hours}h {minutes}m"
        elif hours > 0:
            return f"{hours}h {minutes}m"
        else:
            return f"{minutes}m {seconds}s"
    
    def generate_status(self) -> dict:
        """Generate current bot status"""
        try:
            # Count servers and users
            server_count = len(self.bot.guilds)
            user_count = sum(guild.member_count for guild in self.bot.guilds)
            
            # Get latency in milliseconds
            latency = round(self.bot.latency * 1000)
            
            status = {
                'online': True,
                'servers': server_count,
                'users': user_count,
                'latency': latency,
                'uptime': self.get_uptime(),
                'last_update': datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S UTC'),
                'bot_name': str(self.bot.user),
                'bot_id': str(self.bot.user.id) if self.bot.user else None
            }
            
            return status
        
        except Exception as e:
            print(f"Error generating status: {e}")
            return {
                'online': False,
                'error': str(e),
                'last_update': datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S UTC')
            }
    
    def save_status_local(self, status: dict) -> bool:
        """Save status to local JSON file"""
        try:
            with open(self.status_file, 'w') as f:
                json.dump(status, f, indent=2)
            print(f"✅ Status saved locally to {self.status_file}")
            return True
        except Exception as e:
            print(f"❌ Error saving status locally: {e}")
            return False
    
    def upload_to_ftp(self, local_file: str) -> bool:
        """Upload status file to FTP server (000webhost)"""
        if not self.ftp_config:
            return False
        
        try:
            # Connect to FTP
            ftp = ftplib.FTP()
            ftp.connect(self.ftp_config['host'], self.ftp_config.get('port', 21))
            ftp.login(self.ftp_config['username'], self.ftp_config['password'])
            
            # Change to remote directory if specified
            if 'remote_dir' in self.ftp_config:
                ftp.cwd(self.ftp_config['remote_dir'])
            
            # Upload file
            with open(local_file, 'rb') as f:
                ftp.storbinary(f'STOR {os.path.basename(local_file)}', f)
            
            ftp.quit()
            print(f"✅ Status uploaded to FTP server")
            return True
        
        except Exception as e:
            print(f"❌ Error uploading to FTP: {e}")
            return False
    
    def update(self) -> bool:
        """Generate status and save/upload it"""
        # Generate status
        status = self.generate_status()
        
        # Save locally
        if not self.save_status_local(status):
            return False
        
        # Upload to FTP if configured
        if self.ftp_config:
            self.upload_to_ftp(self.status_file)
        
        return True


# Example configuration for 000webhost
"""
FTP_CONFIG = {
    'host': 'files.000webhost.com',  # or ftp.yourdomain.com
    'port': 21,
    'username': 'your_ftp_username',
    'password': 'your_ftp_password',
    'remote_dir': 'public_html'  # or the directory where your website files are
}
"""



