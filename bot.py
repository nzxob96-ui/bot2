import discord
from discord.ext import commands
import asyncio
import os
import json
from datetime import datetime, timedelta
from spotify_checker import SpotifyChecker
import io
import random

# Bot setup
intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix='!', intents=intents)

# Configuration
BOT_TOKEN = os.getenv('MTQyNzYwNTQ0MTQ5NTY5NTQyMA.G5oSPQ.nTD3yoDo-XgOhnZI5GH9F1COAPFtXiRKsVM_B8', 'MTQyNzYwNTQ0MTQ5NTY5NTQyMA.G5oSPQ.nTD3yoDo-XgOhnZI5GH9F1COAPFtXiRKsVM_B8')
ADMIN_ROLE_ID = int(os.getenv('ADMIN_ROLE_ID', '0'))  # Set to 0 to allow everyone

# Initialize checker
checker = SpotifyChecker()

# UI Configuration
SPOTIFY_GREEN = 0x1DB954
SPOTIFY_BLACK = 0x191414
SPOTIFY_WHITE = 0xFFFFFF
ERROR_RED = 0xFF0000
WARNING_ORANGE = 0xFF8C00
INFO_BLUE = 0x00BFFF
SUCCESS_GREEN = 0x00FF00

# Custom emojis for better UI
EMOJIS = {
    'spotify': '🎵',
    'success': '✅',
    'error': '❌',
    'warning': '⚠️',
    'info': 'ℹ️',
    'loading': '🔄',
    'stats': '📊',
    'user': '👤',
    'globe': '🌍',
    'crown': '👑',
    'credit_card': '💳',
    'gift': '🎁',
    'package': '📦',
    'lock': '🔒',
    'unlock': '🔓',
    'gear': '⚙️',
    'chart': '📈',
    'time': '⏰',
    'shield': '🛡️',
    'rocket': '🚀'
}

def create_embed(title, description="", color=INFO_BLUE, emoji=None, **kwargs):
    """Create a beautifully formatted Discord embed"""
    if emoji:
        title = f"{emoji} {title}"
    
    embed = discord.Embed(
        title=title,
        description=description,
        color=color,
        timestamp=datetime.utcnow(),
        **kwargs
    )
    
    # Add a subtle border effect
    embed.set_footer(text="Spotify Cookie Checker • Made with ❤️")
    return embed

def create_success_embed(title, description="", **kwargs):
    """Create a success embed with green color"""
    return create_embed(title, description, SPOTIFY_GREEN, EMOJIS['success'], **kwargs)

def create_error_embed(title, description="", **kwargs):
    """Create an error embed with red color"""
    return create_embed(title, description, ERROR_RED, EMOJIS['error'], **kwargs)

def create_warning_embed(title, description="", **kwargs):
    """Create a warning embed with orange color"""
    return create_embed(title, description, WARNING_ORANGE, EMOJIS['warning'], **kwargs)

def create_loading_embed(title, description="", **kwargs):
    """Create a loading embed with animated spinner"""
    return create_embed(title, description, INFO_BLUE, EMOJIS['loading'], **kwargs)

def create_info_embed(title, description="", **kwargs):
    """Create an info embed with blue color"""
    return create_embed(title, description, INFO_BLUE, EMOJIS['info'], **kwargs)

def add_user_footer(embed, user):
    """Add user information to embed footer"""
    embed.set_footer(
        text=f"Requested by {user.name} • Spotify Cookie Checker",
        icon_url=user.avatar.url if user.avatar else None
    )
    return embed

# Interactive Views for better UX
class HelpView(discord.ui.View):
    """Interactive help view with buttons"""
    
    def __init__(self, ctx):
        super().__init__(timeout=300)  # 5 minutes timeout
        self.ctx = ctx
    
    @discord.ui.button(label="Cookie Info", style=discord.ButtonStyle.primary, emoji="📋")
    async def cookie_info(self, interaction: discord.Interaction, button: discord.ui.Button):
        """Show cookie format information"""
        embed = create_info_embed(
            "Cookie Format Information",
            f"{EMOJIS['package']} **Supported Spotify cookie formats**\n\n{EMOJIS['info']} Learn how to extract and format your Spotify cookies correctly."
        )
        
        netscape_example = """# Netscape HTTP Cookie File
.spotify.com	TRUE	/	FALSE	1234567890	sp_dc	YOUR_COOKIE_VALUE"""
        
        json_example = """[
  {
    "domain": ".spotify.com",
    "name": "sp_dc",
    "value": "YOUR_COOKIE_VALUE",
    "path": "/",
    "expires": 1234567890
  }
]"""
        
        embed.add_field(
            name=f"{EMOJIS['package']} Netscape Format (.txt)",
            value=f"```{netscape_example}```",
            inline=False
        )
        
        embed.add_field(
            name=f"{EMOJIS['package']} JSON Format (.json)",
            value=f"```json\n{json_example}```",
            inline=False
        )
        
        embed.add_field(
            name=f"{EMOJIS['info']} Step-by-Step Guide",
            value="**1.** Login to Spotify in your browser\n**2.** Open Developer Tools (F12)\n**3.** Go to Application/Storage tab\n**4.** Find 'sp_dc' cookie under Cookies\n**5.** Copy the value and format it",
            inline=False
        )
        
        add_user_footer(embed, self.ctx.author)
        await interaction.response.edit_message(embed=embed, view=self)
    
    @discord.ui.button(label="Bot Stats", style=discord.ButtonStyle.secondary, emoji="📊")
    async def bot_stats(self, interaction: discord.Interaction, button: discord.ui.Button):
        """Show bot statistics"""
        # Calculate uptime
        uptime = datetime.utcnow() - self.ctx.bot.start_time if hasattr(self.ctx.bot, 'start_time') else timedelta(seconds=0)
        uptime_str = str(uptime).split('.')[0]  # Remove microseconds
        
        embed = create_info_embed(
            "Bot Statistics",
            f"{EMOJIS['spotify']} **Spotify Cookie Checker Bot**\n\n{EMOJIS['rocket']} Real-time bot performance and statistics"
        )
        
        # Server and user stats
        embed.add_field(
            name=f"{EMOJIS['chart']} Server Statistics", 
            value=f"**{len(self.ctx.bot.guilds)}** servers connected\n**{len(self.ctx.bot.users)}** total users", 
            inline=True
        )
        
        # Performance stats
        latency_ms = round(self.ctx.bot.latency * 1000)
        latency_status = "🟢 Excellent" if latency_ms < 100 else "🟡 Good" if latency_ms < 200 else "🔴 Poor"
        
        embed.add_field(
            name=f"{EMOJIS['time']} Performance", 
            value=f"**{latency_ms}ms** latency\n{latency_status}", 
            inline=True
        )
        
        add_user_footer(embed, self.ctx.author)
        await interaction.response.edit_message(embed=embed, view=self)
    
    @discord.ui.button(label="Back to Help", style=discord.ButtonStyle.success, emoji="🔙")
    async def back_to_help(self, interaction: discord.Interaction, button: discord.ui.Button):
        """Return to main help"""
        embed = create_info_embed(
            "Bot Help & Commands",
            f"{EMOJIS['spotify']} **Spotify Cookie Checker Bot**\n\n{EMOJIS['info']} Complete guide to using the bot's features."
        )
        
        # Main commands
        embed.add_field(
            name=f"{EMOJIS['success']} Cookie Validation",
            value="**`!check`** - Validate single cookie\n• Upload .txt or .json file\n• Get detailed account information\n• 10 second cooldown",
            inline=False
        )
        
        embed.add_field(
            name=f"{EMOJIS['chart']} Bulk Operations (Admin)",
            value="**`!bulk`** - Bulk cookie validation\n• Check multiple cookies at once\n• Real-time progress tracking\n• 1 minute cooldown",
            inline=False
        )
        
        embed.add_field(
            name=f"{EMOJIS['gear']} Configuration (Admin)",
            value="**`!setproxy`** - Configure proxy settings\n• Set proxy for all requests\n• Clear proxy for direct connection\n• 30 second cooldown",
            inline=False
        )
        
        embed.add_field(
            name=f"{EMOJIS['stats']} Information Commands",
            value="**`!stats`** - Bot statistics & performance\n**`!info`** - Cookie format examples\n**`!helpbot`** - Interactive help with buttons",
            inline=False
        )
        
        add_user_footer(embed, self.ctx.author)
        await interaction.response.edit_message(embed=embed, view=self)

class ResultView(discord.ui.View):
    """Interactive view for cookie check results"""
    
    def __init__(self, ctx, result_data=None):
        super().__init__(timeout=600)  # 10 minutes timeout
        self.ctx = ctx
        self.result_data = result_data
    
    @discord.ui.button(label="Export Result", style=discord.ButtonStyle.primary, emoji="💾")
    async def export_result(self, interaction: discord.Interaction, button: discord.ui.Button):
        """Export the result as a file"""
        if not self.result_data:
            await interaction.response.send_message("No result data available for export.", ephemeral=True)
            return
        
        # Create export content
        export_content = f"""Spotify Cookie Check Result
{'=' * 50}

Status: {self.result_data.get('status', 'Unknown')}
Timestamp: {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')} UTC
Checked by: {self.ctx.author.name}

{'=' * 50}
"""
        
        if 'info' in self.result_data:
            info = self.result_data['info']
            export_content += f"""
Account Information:
- Plan: {info.get('plan', 'Unknown')}
- Country: {info.get('country', 'Unknown')}
- Owner: {'Yes' if info.get('owner') else 'No'}
- Autopay: {'Enabled' if info.get('autopay') else 'Disabled'}
- Trial: {'Yes' if info.get('trial') else 'No'}
"""
        
        if 'error' in self.result_data:
            export_content += f"\nError: {self.result_data['error']}\n"
        
        export_content += "\n" + "=" * 50
        export_content += "\nGenerated by Spotify Cookie Checker Bot"
        
        # Create file
        file = discord.File(
            io.BytesIO(export_content.encode('utf-8')),
            filename=f"spotify_check_result_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        )
        
        await interaction.response.send_message("📄 Result exported successfully!", file=file, ephemeral=True)
    
    @discord.ui.button(label="Check Another", style=discord.ButtonStyle.secondary, emoji="🔄")
    async def check_another(self, interaction: discord.Interaction, button: discord.ui.Button):
        """Show instructions for checking another cookie"""
        embed = create_info_embed(
            "Check Another Cookie",
            f"{EMOJIS['success']} **Ready for another validation!**\n\n{EMOJIS['info']} Upload a new cookie file using the `!check` command."
        )
        
        embed.add_field(
            name=f"{EMOJIS['package']} Supported Formats",
            value="• **Netscape** (.txt files)\n• **JSON** (.json files)",
            inline=False
        )
        
        embed.add_field(
            name=f"{EMOJIS['info']} Quick Tips",
            value="• Make sure the file contains valid cookies\n• Check `!info` for format examples\n• Each check has a 10-second cooldown",
            inline=False
        )
        
        add_user_footer(embed, self.ctx.author)
        await interaction.response.edit_message(embed=embed, view=None)
    
    @discord.ui.button(label="Get Help", style=discord.ButtonStyle.success, emoji="❓")
    async def get_help(self, interaction: discord.Interaction, button: discord.ui.Button):
        """Show help information"""
        embed = create_info_embed(
            "Need Help?",
            f"{EMOJIS['info']} **Here are some helpful resources:**"
        )
        
        embed.add_field(
            name=f"{EMOJIS['package']} Cookie Format Help",
            value="Use `!info` for detailed cookie format examples and extraction guides.",
            inline=False
        )
        
        embed.add_field(
            name=f"{EMOJIS['stats']} Bot Information",
            value="Use `!stats` to see bot performance and server statistics.",
            inline=False
        )
        
        embed.add_field(
            name=f"{EMOJIS['success']} All Commands",
            value="Use `!helpbot` to see all available commands and their usage.",
            inline=False
        )
        
        add_user_footer(embed, self.ctx.author)
        await interaction.response.edit_message(embed=embed, view=None)

@bot.event
async def on_ready():
    bot.start_time = datetime.utcnow()  # Track bot start time for uptime calculation
    print(f'{EMOJIS["spotify"]} {bot.user} is now online!')
    print(f'Bot ID: {bot.user.id}')
    print('━' * 50)
    
    # Set a more dynamic status
    activities = [
        discord.Game(name="!help | Spotify Cookie Checker"),
        discord.Activity(type=discord.ActivityType.listening, name="Spotify Premium"),
        discord.Activity(type=discord.ActivityType.watching, name="for cookie uploads"),
        discord.Activity(type=discord.ActivityType.streaming, name="Cookie Validation", url="https://spotify.com")
    ]
    
    await bot.change_presence(activity=random.choice(activities))

def is_admin(ctx):
    """Check if user has admin role or is server owner"""
    if ADMIN_ROLE_ID == 0:
        return True
    if ctx.author.id == ctx.guild.owner_id:
        return True
    return any(role.id == ADMIN_ROLE_ID for role in ctx.author.roles)

@bot.command(name='check', help='Check Spotify cookies from uploaded file')
@commands.cooldown(1, 10, commands.BucketType.user)  # 10 seconds cooldown per user
async def check_cookies(ctx):
    """Check Spotify cookies from an uploaded file"""
    
    # Check for attachments
    if not ctx.message.attachments:
        embed = create_error_embed(
            "No File Attached",
            "Please attach a cookie file (.txt or .json) with your command!"
        )
        embed.add_field(
            name=f"{EMOJIS['info']} Usage", 
            value="```!check``` (attach file)", 
            inline=False
        )
        embed.add_field(
            name=f"{EMOJIS['package']} Supported Formats", 
            value="• **Netscape** (.txt)\n• **JSON** (.json)", 
            inline=False
        )
        embed.add_field(
            name=f"{EMOJIS['info']} Need Help?",
            value="Use `!info` for detailed format examples",
            inline=False
        )
        add_user_footer(embed, ctx.author)
        await ctx.send(embed=embed)
        return
    
    attachment = ctx.message.attachments[0]
    
    # Verify file type
    if not (attachment.filename.endswith('.txt') or attachment.filename.endswith('.json')):
        embed = create_error_embed(
            "Invalid File Type",
            f"**{attachment.filename}** is not a supported file type!"
        )
        embed.add_field(
            name=f"{EMOJIS['package']} Supported Types",
            value="• `.txt` - Netscape format\n• `.json` - JSON format",
            inline=False
        )
        embed.add_field(
            name=f"{EMOJIS['info']} File Info",
            value=f"**Size:** {attachment.size:,} bytes\n**Type:** {attachment.content_type}",
            inline=True
        )
        add_user_footer(embed, ctx.author)
        await ctx.send(embed=embed)
        return
    
    # Download file
    try:
        file_content = await attachment.read()
        file_content = file_content.decode('utf-8')
    except Exception as e:
        embed = create_error_embed(
            "Error Reading File",
            f"Could not read the file: `{str(e)}`"
        )
        embed.add_field(
            name=f"{EMOJIS['info']} Troubleshooting",
            value="• Check if the file is corrupted\n• Ensure file size is reasonable\n• Try re-uploading the file",
            inline=False
        )
        add_user_footer(embed, ctx.author)
        await ctx.send(embed=embed)
        return
    
    # Initial status message with better loading animation
    status_embed = create_loading_embed(
        "Checking Cookies...",
        "Please wait while I validate your Spotify cookies.\nThis may take a few moments..."
    )
    status_embed.add_field(
        name=f"{EMOJIS['info']} File Details",
        value=f"**Name:** {attachment.filename}\n**Size:** {attachment.size:,} bytes",
        inline=True
    )
    status_embed.add_field(
        name=f"{EMOJIS['time']} Estimated Time",
        value="~2-5 seconds",
        inline=True
    )
    add_user_footer(status_embed, ctx.author)
    status_msg = await ctx.send(embed=status_embed)
    
    # Parse and check cookies
    try:
        cookies = checker.parse_cookie_file(file_content, attachment.filename)
        
        if not cookies:
            embed = discord.Embed(
                title="❌ No Valid Cookies Found",
                description="The file doesn't contain any valid cookies.",
                color=discord.Color.red()
            )
            await status_msg.edit(embed=embed)
            return
        
        # Check cookies
        result = await asyncio.to_thread(checker.check_cookie, cookies)
        
        # Create result embed
        if result['status'] == 'working':
            info = result.get('info', {})
            
            embed = create_success_embed(
                "Valid Spotify Account",
                f"🎉 **Congratulations!** This cookie is valid and active!\n\n{EMOJIS['rocket']} Account details extracted successfully."
            )
            
            # Main account info
            plan = info.get('plan', 'Unknown')
            country = info.get('country', 'Unknown')
            owner = info.get('owner', False)
            display_name = info.get('display_name', info.get('displayName', 'Unknown'))
            email = info.get('email', 'Unknown')
            
            embed.add_field(
                name=f"{EMOJIS['stats']} Subscription Plan", 
                value=f"**{plan}**", 
                inline=True
            )
            embed.add_field(
                name=f"{EMOJIS['globe']} Country", 
                value=f"**{country}**", 
                inline=True
            )
            embed.add_field(
                name=f"{EMOJIS['crown']} Account Owner", 
                value=f"**{'Yes' if owner else 'No'}**", 
                inline=True
            )
            
            # Additional account details
            if display_name != 'Unknown':
                embed.add_field(
                    name=f"{EMOJIS['user']} Display Name", 
                    value=f"**{display_name}**", 
                    inline=True
                )
            
            if email != 'Unknown':
                embed.add_field(
                    name=f"{EMOJIS['info']} Email", 
                    value=f"**{email}**", 
                    inline=True
                )
            
            # Profile URL if available
            profile_url = info.get('profile_url', info.get('external_urls', ''))
            if profile_url:
                embed.add_field(
                    name=f"{EMOJIS['globe']} Profile URL", 
                    value=f"[Visit Profile]({profile_url})", 
                    inline=True
                )
            
            # Family plan invite link if available
            invite_link = info.get('invite_link', '')
            if invite_link:
                embed.add_field(
                    name=f"{EMOJIS['gift']} Family Invite Link", 
                    value=f"[Join Family Plan]({invite_link})", 
                    inline=False
                )
                embed.add_field(
                    name=f"{EMOJIS['info']} Family Details", 
                    value=f"**Members:** {info.get('family_size', 0)}/6\n**Admin:** {'Yes' if info.get('family_admin') else 'No'}", 
                inline=True
            )
            
            # Additional details
            if 'autopay' in info:
                autopay_status = "Enabled" if info['autopay'] else "Disabled"
                autopay_emoji = EMOJIS['credit_card'] if info['autopay'] else EMOJIS['lock']
                embed.add_field(
                    name=f"{autopay_emoji} Autopay", 
                    value=f"**{autopay_status}**", 
                    inline=True
                )
            
            if 'trial' in info:
                trial_status = "Active" if info['trial'] else "Inactive"
                trial_emoji = EMOJIS['gift'] if info['trial'] else "⏰"
                embed.add_field(
                    name=f"{trial_emoji} Trial Status", 
                    value=f"**{trial_status}**", 
                    inline=True
                )
            
            # Add product details if available
            if 'product' in info:
                embed.add_field(
                    name=f"{EMOJIS['package']} Product Details", 
                    value=f"```{info['product']}```", 
                    inline=False
                )
            
            # Add a nice visual separator
            embed.add_field(
                name="━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━",
                value=f"{EMOJIS['success']} **Cookie validation successful!**",
                inline=False
            )
            
            add_user_footer(embed, ctx.author)
            
            # Create interactive view for the result
            view = ResultView(ctx, result)
            
            # Create output file
            output_content = f"""✅ VALID SPOTIFY ACCOUNT
{'=' * 50}

Plan: {info.get('plan', 'Unknown')}
Country: {info.get('country', 'Unknown')}
Owner: {'Yes' if info.get('owner') else 'No'}
Autopay: {'Enabled' if info.get('autopay') else 'Disabled'}
Trial: {'Yes' if info.get('trial') else 'No'}

Checked by: github.com/harshitkamboj
Timestamp: {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')} UTC

{'=' * 50}
SPOTIFY COOKIE 👇

{file_content}
"""
            output_file = discord.File(
                io.BytesIO(output_content.encode('utf-8')),
                filename=f"{info.get('country', 'XX')}_{info.get('plan', 'Unknown').replace(' ', '-')}_{datetime.now().strftime('%Y%m%d%H%M%S')}.txt"
            )
            
            await status_msg.edit(embed=embed, view=view)
            await ctx.send(file=output_file)
            
        elif result['status'] == 'unsubscribed':
            info = result.get('info', {})
            
            embed = create_warning_embed(
                "Valid But Unsubscribed",
                f"⚠️ This cookie is valid but the account has **no active subscription**.\n\n{EMOJIS['info']} The account exists but is using the free tier."
            )
            
            plan = info.get('plan', 'Free')
            country = info.get('country', 'Unknown')
            
            embed.add_field(
                name=f"{EMOJIS['stats']} Current Plan", 
                value=f"**{plan}**", 
                inline=True
            )
            embed.add_field(
                name=f"{EMOJIS['globe']} Country", 
                value=f"**{country}**", 
                inline=True
            )
            
            embed.add_field(
                name=f"{EMOJIS['info']} What This Means",
                value="• Cookie is valid and working\n• Account exists on Spotify\n• No premium subscription active\n• Limited to free tier features",
                inline=False
            )
            
            add_user_footer(embed, ctx.author)
            
            # Create interactive view for unsubscribed result
            view = ResultView(ctx, result)
            await status_msg.edit(embed=embed, view=view)
            
        else:
            embed = create_error_embed(
                "Invalid Cookie",
                f"❌ This cookie is **expired** or **invalid**.\n\n{EMOJIS['info']} The cookie could not be authenticated with Spotify's servers."
            )
            
            if 'error' in result:
                embed.add_field(
                    name=f"{EMOJIS['error']} Error Details", 
                    value=f"```{result['error']}```", 
                    inline=False
                )
            
            embed.add_field(
                name=f"{EMOJIS['info']} Possible Causes",
                value="• Cookie has expired\n• Account was deleted/suspended\n• Cookie format is incorrect\n• Network connectivity issues",
                inline=False
            )
            
            embed.add_field(
                name=f"{EMOJIS['info']} Troubleshooting",
                value="• Try getting a fresh cookie\n• Check your internet connection\n• Verify cookie format with `!info`",
                inline=False
            )
            
            add_user_footer(embed, ctx.author)
            
            # Create interactive view for invalid result
            view = ResultView(ctx, result)
            await status_msg.edit(embed=embed, view=view)
    
    except Exception as e:
        embed = create_error_embed(
            "Unexpected Error",
            f"An unexpected error occurred while checking the cookie."
        )
        embed.add_field(
            name=f"{EMOJIS['error']} Error Details", 
            value=f"```{str(e)}```", 
            inline=False
        )
        embed.add_field(
            name=f"{EMOJIS['info']} What To Do",
            value="• Try again in a few moments\n• Check your internet connection\n• Contact support if the issue persists",
            inline=False
        )
        add_user_footer(embed, ctx.author)
        await status_msg.edit(embed=embed)

@bot.command(name='bulk', help='Check multiple cookies (admin only)')
@commands.cooldown(1, 60, commands.BucketType.user)  # 1 minute cooldown per user
async def bulk_check(ctx):
    """Bulk check multiple cookies from a file"""
    
    if not is_admin(ctx):
        embed = create_error_embed(
            "Permission Denied",
            f"🔒 You need **admin permissions** to use this command!\n\n{EMOJIS['info']} This command is restricted to prevent abuse."
        )
        embed.add_field(
            name=f"{EMOJIS['info']} How to Get Access",
            value="• Contact a server administrator\n• Ask for the admin role to be assigned\n• Use `!check` for single cookie validation",
            inline=False
        )
        add_user_footer(embed, ctx.author)
        await ctx.send(embed=embed)
        return
    
    if not ctx.message.attachments:
        embed = create_error_embed(
            "No File Attached",
            "Please attach a file with multiple cookies for bulk checking!"
        )
        embed.add_field(
            name=f"{EMOJIS['info']} File Format",
            value="• One cookie per line\n• Supports both .txt and .json files\n• Maximum 100 cookies per batch",
            inline=False
        )
        embed.add_field(
            name=f"{EMOJIS['info']} Usage",
            value="```!bulk``` (attach file with multiple cookies)",
            inline=False
        )
        add_user_footer(embed, ctx.author)
        await ctx.send(embed=embed)
        return
    
    attachment = ctx.message.attachments[0]
    
    try:
        file_content = await attachment.read()
        file_content = file_content.decode('utf-8')
        
        # Use the new multiple cookie parser
        cookies_list = checker.parse_multiple_cookies(file_content, attachment.filename)
        
        if not cookies_list:
            embed = create_error_embed(
                "No Valid Cookies Found",
                "The file doesn't contain any valid cookies in a supported format."
            )
            embed.add_field(
                name=f"{EMOJIS['info']} Supported Formats",
                value="• **JSON Arrays:** `[{...}, {...}]`\n• **Multiple JSON Objects:** One per line\n• **Text Format:** Multiple cookies separated by double newlines\n• **Netscape Format:** Standard cookie files",
                inline=False
            )
            add_user_footer(embed, ctx.author)
            await ctx.send(embed=embed)
            return
        
        total_cookies = len(cookies_list)
        
    except Exception as e:
        embed = create_error_embed(
            "Error Reading File",
            f"Could not read the file: `{str(e)}`"
        )
        embed.add_field(
            name=f"{EMOJIS['info']} Troubleshooting",
            value="• Check if the file is corrupted\n• Ensure file size is reasonable\n• Try re-uploading the file",
            inline=False
        )
        add_user_footer(embed, ctx.author)
        await ctx.send(embed=embed)
        return
    
    # Initial status with better progress tracking
    status_embed = create_loading_embed(
        "Bulk Checking Cookies...",
        f"🚀 Starting bulk validation of **{total_cookies}** cookies...\n\n{EMOJIS['info']} This process may take several minutes depending on the number of cookies."
    )
    
    status_embed.add_field(
        name=f"{EMOJIS['chart']} Progress", 
        value="**0%** (0/" + str(total_cookies) + ")", 
        inline=True
    )
    status_embed.add_field(
        name=f"{EMOJIS['success']} Working", 
        value="**0**", 
        inline=True
    )
    status_embed.add_field(
        name=f"{EMOJIS['error']} Failed", 
        value="**0**", 
        inline=True
    )
    
    status_embed.add_field(
        name=f"{EMOJIS['time']} Estimated Time",
        value=f"~{total_cookies * 2} seconds",
        inline=False
    )
    
    add_user_footer(status_embed, ctx.author)
    status_msg = await ctx.send(embed=status_embed)
    
    # Process cookies
    working = []
    failed = []
    unsubscribed = []
    
    for idx, cookies in enumerate(cookies_list):
        try:
            result = await asyncio.to_thread(checker.check_cookie, cookies)
            
            if result['status'] == 'working':
                working.append(result)
            elif result['status'] == 'unsubscribed':
                unsubscribed.append(result)
            else:
                failed.append(result)
            
            if (idx + 1) % 5 == 0 or idx == len(cookies_list) - 1:
                progress = int(((idx + 1) / len(cookies_list)) * 100)
                completed = idx + 1
                total = len(cookies_list)
                progress_bar = "█" * int(progress / 5) + "░" * (20 - int(progress / 5))
                
                status_embed.set_field_at(0, 
                    name=f"{EMOJIS['chart']} Progress", 
                    value=f"**{progress}%** ({completed}/{total})\n```{progress_bar}```", 
                    inline=True
                )
                status_embed.set_field_at(1, 
                    name=f"{EMOJIS['success']} Working", 
                    value=f"**{len(working)}**", 
                    inline=True
                )
                status_embed.set_field_at(2, 
                    name=f"{EMOJIS['error']} Failed", 
                    value=f"**{len(failed) + len(unsubscribed)}**", 
                    inline=True
                )
                await status_msg.edit(embed=status_embed)
        
        except Exception as e:
            failed.append({'status': 'error', 'error': str(e)})
    
    # Final results with detailed statistics
    total_checked = len(cookies_list)
    success_rate = int((len(working) / total_checked) * 100) if total_checked > 0 else 0
    
    result_embed = create_success_embed(
        "Bulk Check Complete",
        f"🎉 **Bulk validation finished!** Successfully checked **{total_checked}** cookies.\n\n{EMOJIS['chart']} **Success Rate:** {success_rate}%"
    )
    
    # Success rate visualization
    success_bar = "█" * int(success_rate / 5) + "░" * (20 - int(success_rate / 5))
    
    result_embed.add_field(
        name=f"{EMOJIS['success']} Working Subscribed", 
        value=f"**{len(working)}** cookies", 
        inline=True
    )
    result_embed.add_field(
        name=f"{EMOJIS['warning']} Unsubscribed", 
        value=f"**{len(unsubscribed)}** cookies", 
        inline=True
    )
    result_embed.add_field(
        name=f"{EMOJIS['error']} Failed/Invalid", 
        value=f"**{len(failed)}** cookies", 
        inline=True
    )
    
    result_embed.add_field(
        name=f"{EMOJIS['chart']} Success Rate",
        value=f"**{success_rate}%**\n```{success_bar}```",
        inline=False
    )
    
    # Add summary statistics
    if len(working) > 0:
        result_embed.add_field(
            name=f"{EMOJIS['info']} Working Accounts Summary",
            value=f"• **{len(working)}** valid premium accounts found\n• Ready for export and use",
            inline=False
        )
    
    add_user_footer(result_embed, ctx.author)
    await status_msg.edit(embed=result_embed)
    
    # Create output files
    if working:
        export_embed = create_success_embed(
            "Exporting Working Cookies...",
            f"📁 **Creating export files for {len(working)} working accounts...**\n\n{EMOJIS['info']} You'll receive 3 files: summary, JSON format, and simple text format."
        )
        add_user_footer(export_embed, ctx.author)
        await ctx.send(embed=export_embed)
        # Create summary file with enhanced information
        working_content = "✅ WORKING SPOTIFY ACCOUNTS\n" + "=" * 50 + "\n\n"
        for idx, acc in enumerate(working, 1):
            info = acc.get('info', {})
            working_content += f"Account #{idx}\n"
            working_content += f"Plan: {info.get('plan', 'Unknown')}\n"
            working_content += f"Country: {info.get('country', 'Unknown')}\n"
            working_content += f"Owner: {'Yes' if info.get('owner') else 'No'}\n"
            working_content += f"Display Name: {info.get('display_name', info.get('displayName', 'Unknown'))}\n"
            working_content += f"Email: {info.get('email', 'Unknown')}\n"
            working_content += f"Spotify ID: {info.get('spotify_id', info.get('id', 'Unknown'))}\n"
            working_content += f"Autopay: {'Enabled' if info.get('autopay') else 'Disabled'}\n"
            working_content += f"Trial: {'Yes' if info.get('trial') else 'No'}\n"
            
            # Add enhanced profile information
            if info.get('followers', 0) > 0:
                working_content += f"Followers: {info.get('followers', 0)}\n"
            
            if info.get('product_type', 'Unknown') != 'Unknown':
                working_content += f"Product Type: {info.get('product_type', 'Unknown')}\n"
            
            if info.get('account_type', 'Unknown') != 'Unknown':
                working_content += f"Account Type: {info.get('account_type', 'Unknown')}\n"
            
            # Add profile URL if available
            profile_url = info.get('profile_url', info.get('external_urls', ''))
            if profile_url and profile_url != 'Unknown':
                working_content += f"Profile URL: {profile_url}\n"
            
            # Add invite link if available
            invite_link = info.get('invite_link', '')
            if invite_link:
                working_content += f"Family Invite Link: {invite_link}\n"
                working_content += f"Family Members: {info.get('family_size', 0)}/6\n"
                working_content += f"Family Admin: {'Yes' if info.get('family_admin') else 'No'}\n"
            
            # Add subscription details if available
            if info.get('next_billing_date') and info.get('next_billing_date') != 'Unknown':
                working_content += f"Next Billing: {info.get('next_billing_date')}\n"
            if info.get('payment_method') and info.get('payment_method') != 'Unknown':
                working_content += f"Payment Method: {info.get('payment_method')}\n"
            
            # Add additional information if available
            if info.get('subscription_status') and info.get('subscription_status') != 'Unknown':
                working_content += f"Subscription Status: {info.get('subscription_status')}\n"
            
            working_content += "-" * 30 + "\n\n"
        
        summary_file = discord.File(
            io.BytesIO(working_content.encode('utf-8')),
            filename=f"working_accounts_{datetime.now().strftime('%Y%m%d%H%M%S')}.txt"
        )
        await ctx.send(file=summary_file)
        
        # Create cookie export file (JSON format)
        export_cookies = []
        for idx, acc in enumerate(working, 1):
            info = acc.get('info', {})
            # Get the original cookies from the parsed list
            if idx <= len(cookies_list):
                cookie_data = cookies_list[idx - 1]
                export_cookies.append({
                    "account_info": {
                        "plan": info.get('plan', 'Unknown'),
                        "country": info.get('country', 'Unknown'),
                        "owner": info.get('owner', False),
                        "autopay": info.get('autopay', False),
                        "trial": info.get('trial', False),
                        "display_name": info.get('display_name', info.get('displayName', 'Unknown')),
                        "email": info.get('email', 'Unknown'),
                        "spotify_id": info.get('spotify_id', info.get('id', 'Unknown')),
                        "profile_url": info.get('profile_url', info.get('external_urls', '')),
                        "invite_link": info.get('invite_link', ''),
                        "family_admin": info.get('family_admin', False),
                        "family_size": info.get('family_size', 0),
                        "next_billing_date": info.get('next_billing_date', ''),
                        "payment_method": info.get('payment_method', ''),
                        "followers": info.get('followers', 0),
                        "product_type": info.get('product_type', 'Unknown')
                    },
                    "cookies": cookie_data
                })
        
        # Export as JSON
        json_content = json.dumps(export_cookies, indent=2)
        json_file = discord.File(
            io.BytesIO(json_content.encode('utf-8')),
            filename=f"working_cookies_{datetime.now().strftime('%Y%m%d%H%M%S')}.json"
        )
        await ctx.send(file=json_file)
        
        # Also create a simple text format for easy use
        simple_cookies_content = "✅ WORKING SPOTIFY COOKIES\n" + "=" * 50 + "\n\n"
        for idx, acc in enumerate(working, 1):
            info = acc.get('info', {})
            if idx <= len(cookies_list):
                cookie_data = cookies_list[idx - 1]
                display_name = info.get('display_name', info.get('displayName', 'Unknown'))
                simple_cookies_content += f"Account #{idx} ({info.get('plan', 'Unknown')} - {info.get('country', 'Unknown')})\n"
                simple_cookies_content += f"Display Name: {display_name}\n"
                simple_cookies_content += f"Email: {info.get('email', 'Unknown')}\n"
                simple_cookies_content += f"Spotify ID: {info.get('spotify_id', info.get('id', 'Unknown'))}\n"
                simple_cookies_content += f"Autopay: {'Enabled' if info.get('autopay') else 'Disabled'}\n"
                simple_cookies_content += f"Trial: {'Yes' if info.get('trial') else 'No'}\n"
                
                # Add enhanced information
                if info.get('followers', 0) > 0:
                    simple_cookies_content += f"Followers: {info.get('followers', 0)}\n"
                
                if info.get('product_type', 'Unknown') != 'Unknown':
                    simple_cookies_content += f"Product Type: {info.get('product_type', 'Unknown')}\n"
                
                # Add profile URL if available
                profile_url = info.get('profile_url', info.get('external_urls', ''))
                if profile_url and profile_url != 'Unknown':
                    simple_cookies_content += f"Profile URL: {profile_url}\n"
                
                # Add invite link if available
                invite_link = info.get('invite_link', '')
                if invite_link:
                    simple_cookies_content += f"Family Invite Link: {invite_link}\n"
                    simple_cookies_content += f"Family Members: {info.get('family_size', 0)}/6\n"
                    simple_cookies_content += f"Family Admin: {'Yes' if info.get('family_admin') else 'No'}\n"
                
                # Add subscription details if available
                if info.get('next_billing_date') and info.get('next_billing_date') != 'Unknown':
                    simple_cookies_content += f"Next Billing: {info.get('next_billing_date')}\n"
                if info.get('payment_method') and info.get('payment_method') != 'Unknown':
                    simple_cookies_content += f"Payment Method: {info.get('payment_method')}\n"
                
                simple_cookies_content += "-" * 40 + "\n"
                simple_cookies_content += "COOKIES:\n"
                for name, value in cookie_data.items():
                    simple_cookies_content += f"{name}={value}\n"
                simple_cookies_content += "\n"
        
        simple_file = discord.File(
            io.BytesIO(simple_cookies_content.encode('utf-8')),
            filename=f"working_cookies_simple_{datetime.now().strftime('%Y%m%d%H%M%S')}.txt"
        )
        await ctx.send(file=simple_file)
        
        # Send completion message
        completion_embed = create_success_embed(
            "Export Complete!",
            f"🎉 **Successfully exported {len(working)} working cookies!**\n\n{EMOJIS['package']} **Files created:**\n• Account summary with full details\n• JSON format with complete account info + cookies\n• Simple text format for easy use"
        )
        completion_embed.add_field(
            name=f"{EMOJIS['info']} Enhanced Information Included",
            value="• **Profile Details**: Display name, email, Spotify ID\n• **Profile URLs**: Direct links to Spotify profiles\n• **Family Invite Links**: Share family plan invites\n• **Subscription Info**: Billing dates, payment methods\n• **Account Stats**: Followers, plan details, admin status\n• **Product Details**: Account type, product type, trial status",
            inline=False
        )
        completion_embed.add_field(
            name=f"{EMOJIS['info']} File Formats",
            value="• **Summary**: Complete account details and stats\n• **JSON**: Structured data with all info + cookies\n• **Simple**: Ready-to-use format with profile links",
            inline=False
        )
        completion_embed.add_field(
            name=f"{EMOJIS['success']} Improvements Made",
            value="• ✅ Enhanced API calls for better data retrieval\n• ✅ Multiple endpoint fallbacks for reliability\n• ✅ Improved field mapping and data extraction\n• ✅ Better rate limiting for bulk operations",
            inline=False
        )
        add_user_footer(completion_embed, ctx.author)
        await ctx.send(embed=completion_embed)

@bot.command(name='setproxy', help='Set proxy for checking (admin only)')
@commands.cooldown(1, 30, commands.BucketType.user)  # 30 seconds cooldown per user
async def set_proxy(ctx, *, proxy: str = None):
    """Set proxy for cookie checking"""
    
    if not is_admin(ctx):
        embed = create_error_embed(
            "Permission Denied",
            f"🔒 You need **admin permissions** to configure proxy settings!"
        )
        embed.add_field(
            name=f"{EMOJIS['info']} Proxy Configuration",
            value="• Only administrators can set proxies\n• Contact a server admin for assistance\n• Proxies help with bulk checking",
            inline=False
        )
        add_user_footer(embed, ctx.author)
        await ctx.send(embed=embed)
        return
    
    if proxy:
        checker.set_proxy(proxy)
        embed = create_success_embed(
            "Proxy Configured",
            f"🌐 **Proxy has been successfully set!**\n\n{EMOJIS['info']} All future requests will use this proxy."
        )
        embed.add_field(
            name=f"{EMOJIS['gear']} Proxy Details",
            value=f"```{proxy}```",
            inline=False
        )
        embed.add_field(
            name=f"{EMOJIS['info']} Usage",
            value="• Use `!setproxy` without arguments to clear\n• Proxy applies to all checking operations\n• Changes take effect immediately",
            inline=False
        )
    else:
        checker.set_proxy(None)
        embed = create_success_embed(
            "Proxy Cleared",
            f"🌐 **Proxy has been removed!**\n\n{EMOJIS['info']} All requests will now use direct connection."
        )
        embed.add_field(
            name=f"{EMOJIS['info']} Connection Status",
            value="• ✅ Direct connection enabled\n• No proxy configured\n• Faster response times expected",
            inline=False
        )
    
    add_user_footer(embed, ctx.author)
    await ctx.send(embed=embed)

@bot.command(name='stats', help='Show bot statistics')
async def stats(ctx):
    """Display bot statistics"""
    
    # Calculate uptime
    uptime = datetime.utcnow() - bot.start_time if hasattr(bot, 'start_time') else timedelta(seconds=0)
    uptime_str = str(uptime).split('.')[0]  # Remove microseconds
    
    embed = create_info_embed(
        "Bot Statistics",
        f"{EMOJIS['spotify']} **Spotify Cookie Checker Bot**\n\n{EMOJIS['rocket']} Real-time bot performance and statistics"
    )
    
    # Server and user stats
    embed.add_field(
        name=f"{EMOJIS['chart']} Server Statistics", 
        value=f"**{len(bot.guilds)}** servers connected\n**{len(bot.users)}** total users", 
        inline=True
    )
    
    # Performance stats
    latency_ms = round(bot.latency * 1000)
    latency_status = "🟢 Excellent" if latency_ms < 100 else "🟡 Good" if latency_ms < 200 else "🔴 Poor"
    
    embed.add_field(
        name=f"{EMOJIS['time']} Performance", 
        value=f"**{latency_ms}ms** latency\n{latency_status}", 
        inline=True
    )
    
    # Bot info
    embed.add_field(
        name=f"{EMOJIS['info']} Bot Information", 
        value=f"**{bot.user.name}**\nID: `{bot.user.id}`", 
        inline=True
    )
    
    # Commands list
    commands_list = "• `!check` - Validate single cookie\n• `!bulk` - Bulk cookie checking (admin)\n• `!setproxy` - Configure proxy (admin)\n• `!stats` - Show this information\n• `!info` - Cookie format help\n• `!helpbot` - Interactive help"
    
    embed.add_field(
        name=f"{EMOJIS['gear']} Available Commands", 
        value=commands_list, 
        inline=False
    )
    
    # Add bot avatar
    if bot.user.avatar:
        embed.set_thumbnail(url=bot.user.avatar.url)
    
    # Add some fun stats
    embed.add_field(
        name=f"{EMOJIS['shield']} Security & Features",
        value="• ✅ Secure cookie validation\n• ✅ Multiple format support\n• ✅ Admin role protection\n• ✅ Error handling\n• ✅ Progress tracking",
        inline=False
    )
    
    embed.add_field(
        name="━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━",
        value=f"{EMOJIS['success']} **Bot is running smoothly!**",
        inline=False
    )
    
    add_user_footer(embed, ctx.author)
    await ctx.send(embed=embed)

@bot.command(name='info', help='Show information about cookie formats')
async def info(ctx):
    """Display information about supported cookie formats"""
    
    embed = create_info_embed(
        "Cookie Format Information",
        f"{EMOJIS['package']} **Supported Spotify cookie formats**\n\n{EMOJIS['info']} Learn how to extract and format your Spotify cookies correctly."
    )
    
    netscape_example = """# Netscape HTTP Cookie File
.spotify.com	TRUE	/	FALSE	1234567890	sp_dc	YOUR_COOKIE_VALUE"""
    
    json_example = """[
  {
    "domain": ".spotify.com",
    "name": "sp_dc",
    "value": "YOUR_COOKIE_VALUE",
    "path": "/",
    "expires": 1234567890
  }
]"""
    
    embed.add_field(
        name=f"{EMOJIS['package']} Netscape Format (.txt)",
        value=f"```{netscape_example}```",
        inline=False
    )
    
    embed.add_field(
        name=f"{EMOJIS['package']} JSON Format (.json)",
        value=f"```json\n{json_example}```",
        inline=False
    )
    
    embed.add_field(
        name=f"{EMOJIS['info']} Step-by-Step Guide",
        value="**1.** Login to Spotify in your browser\n**2.** Open Developer Tools (F12)\n**3.** Go to Application/Storage tab\n**4.** Find 'sp_dc' cookie under Cookies\n**5.** Copy the value and format it",
        inline=False
    )
    
    embed.add_field(
        name=f"{EMOJIS['warning']} Important Notes",
        value="• Only share cookies you own\n• Cookies expire after some time\n• Use `!check` to validate before sharing\n• Keep cookies secure and private",
        inline=False
    )
    
    embed.add_field(
        name=f"{EMOJIS['success']} Ready to Check?",
        value="Use `!check` command with your cookie file to validate!",
        inline=False
    )
    
    add_user_footer(embed, ctx.author)
    await ctx.send(embed=embed)

@bot.command(name='helpbot', help='Show detailed help information')
async def help_command(ctx):
    """Display comprehensive help information with interactive buttons"""
    
    embed = create_info_embed(
        "Bot Help & Commands",
        f"{EMOJIS['spotify']} **Spotify Cookie Checker Bot**\n\n{EMOJIS['info']} Complete guide to using the bot's features.\n\n**💡 Use the buttons below to navigate!**"
    )
    
    # Main commands
    embed.add_field(
        name=f"{EMOJIS['success']} Cookie Validation",
        value="**`!check`** - Validate single cookie\n• Upload .txt or .json file\n• Get detailed account information\n• 10 second cooldown",
        inline=False
    )
    
    embed.add_field(
        name=f"{EMOJIS['chart']} Bulk Operations (Admin)",
        value="**`!bulk`** - Bulk cookie validation\n• Check multiple cookies at once\n• Real-time progress tracking\n• 1 minute cooldown",
        inline=False
    )
    
    embed.add_field(
        name=f"{EMOJIS['gear']} Configuration (Admin)",
        value="**`!setproxy`** - Configure proxy settings\n• Set proxy for all requests\n• Clear proxy for direct connection\n• 30 second cooldown",
        inline=False
    )
    
    embed.add_field(
        name=f"{EMOJIS['stats']} Information Commands",
        value="**`!stats`** - Bot statistics & performance\n**`!info`** - Cookie format examples\n**`!helpbot`** - Interactive help with buttons",
        inline=False
    )
    
    # Quick start guide
    embed.add_field(
        name=f"{EMOJIS['rocket']} Quick Start Guide",
        value="**1.** Get your Spotify cookie (click 'Cookie Info' below)\n**2.** Use `!check` to validate it\n**3.** Check the results and export if needed",
        inline=False
    )
    
    embed.add_field(
        name="━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━",
        value=f"{EMOJIS['success']} **Ready to validate cookies?** Use the buttons below!",
        inline=False
    )
    
    add_user_footer(embed, ctx.author)
    
    # Create and send the interactive view
    view = HelpView(ctx)
    await ctx.send(embed=embed, view=view)

@bot.event
async def on_command_error(ctx, error):
    """Handle command errors with better UI"""
    
    if isinstance(error, commands.CommandNotFound):
        embed = create_error_embed(
            "Unknown Command",
            f"The command `{ctx.invoked_with}` was not found!"
        )
        embed.add_field(
            name=f"{EMOJIS['info']} Available Commands",
            value="• `!check` - Validate single cookie\n• `!bulk` - Bulk validation (admin)\n• `!stats` - Bot statistics\n• `!info` - Format help\n• `!helpbot` - Interactive help\n• `!setproxy` - Configure proxy (admin)",
            inline=False
        )
        embed.add_field(
            name=f"{EMOJIS['info']} Need Help?",
            value="Use `!info` for detailed cookie format information",
            inline=False
        )
        add_user_footer(embed, ctx.author)
        await ctx.send(embed=embed)
        
    elif isinstance(error, commands.MissingRequiredArgument):
        embed = create_error_embed(
            "Missing Required Argument",
            f"Missing required argument: **{error.param.name}**"
        )
        embed.add_field(
            name=f"{EMOJIS['info']} Usage",
            value=f"`{ctx.command.usage}`" if hasattr(ctx.command, 'usage') else f"Use `!help {ctx.command}` for more info",
            inline=False
        )
        add_user_footer(embed, ctx.author)
        await ctx.send(embed=embed)
        
    elif isinstance(error, commands.CommandOnCooldown):
        retry_after = int(error.retry_after)
        embed = create_warning_embed(
            "Command on Cooldown",
            f"⏰ Please wait **{retry_after} seconds** before using this command again."
        )
        embed.add_field(
            name=f"{EMOJIS['info']} Why Cooldowns?",
            value="Cooldowns prevent spam and ensure fair usage for all users.",
            inline=False
        )
        add_user_footer(embed, ctx.author)
        await ctx.send(embed=embed)
        
    else:
        embed = create_error_embed(
            "Unexpected Error",
            "An unexpected error occurred while processing your command."
        )
        embed.add_field(
            name=f"{EMOJIS['info']} What To Do",
            value="• Try again in a few moments\n• Check your command syntax\n• Contact support if the issue persists",
            inline=False
        )
        add_user_footer(embed, ctx.author)
        await ctx.send(embed=embed)
        print(f"Error in {ctx.command}: {error}")

if __name__ == '__main__':
    if BOT_TOKEN == 'YOUR_BOT_TOKEN_HERE':
        print("❌ Please set your Discord bot token!")
        print("Set the DISCORD_BOT_TOKEN environment variable or edit bot.py")
    else:
        bot.run(BOT_TOKEN)

