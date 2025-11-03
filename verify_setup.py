#!/usr/bin/env python3
"""
Setup Verification Script for Spotify Cookie Checker Discord Bot
Run this to verify your installation is correct.
"""

import sys
import os

def print_header(text):
    print("\n" + "=" * 60)
    print(f"  {text}")
    print("=" * 60)

def check_python_version():
    """Check if Python version is 3.8 or higher"""
    print_header("Checking Python Version")
    version = sys.version_info
    print(f"Python Version: {version.major}.{version.minor}.{version.micro}")
    
    if version.major >= 3 and version.minor >= 8:
        print("✅ Python version is compatible!")
        return True
    else:
        print("❌ Python 3.8 or higher is required!")
        return False

def check_dependencies():
    """Check if required packages are installed"""
    print_header("Checking Dependencies")
    
    required = {
        'discord': 'discord.py',
        'requests': 'requests',
        'aiohttp': 'aiohttp',
        'dotenv': 'python-dotenv'
    }
    
    all_installed = True
    
    for module, package in required.items():
        try:
            __import__(module)
            print(f"✅ {package} is installed")
        except ImportError:
            print(f"❌ {package} is NOT installed")
            all_installed = False
    
    if not all_installed:
        print("\n⚠️ Install missing packages with:")
        print("   pip install -r requirements.txt")
    
    return all_installed

def check_files():
    """Check if required files exist"""
    print_header("Checking Required Files")
    
    required_files = [
        'bot.py',
        'spotify_checker.py',
        'requirements.txt',
        'README.md'
    ]
    
    all_exist = True
    
    for file in required_files:
        if os.path.exists(file):
            print(f"✅ {file} exists")
        else:
            print(f"❌ {file} is missing!")
            all_exist = False
    
    return all_exist

def check_configuration():
    """Check if bot is configured"""
    print_header("Checking Configuration")
    
    configured = False
    
    # Check .env file
    if os.path.exists('.env'):
        print("✅ .env file exists")
        with open('.env', 'r') as f:
            content = f.read()
            if 'DISCORD_BOT_TOKEN' in content and 'your_bot_token_here' not in content.lower():
                print("✅ Bot token appears to be configured")
                configured = True
            else:
                print("⚠️ Bot token not configured in .env")
    else:
        print("⚠️ .env file not found")
    
    # Check bot.py
    if not configured:
        try:
            with open('bot.py', 'r') as f:
                content = f.read()
                if 'YOUR_BOT_TOKEN_HERE' not in content:
                    print("✅ Bot token might be configured in bot.py")
                    configured = True
                else:
                    print("⚠️ Bot token not configured")
        except:
            pass
    
    if not configured:
        print("\n⚠️ Please configure your bot token:")
        print("   Option 1: Create .env file with DISCORD_BOT_TOKEN")
        print("   Option 2: Edit bot.py and set BOT_TOKEN variable")
    
    return configured

def check_documentation():
    """Check if documentation files exist"""
    print_header("Checking Documentation")
    
    docs = [
        'README.md',
        'SETUP_GUIDE.md',
        'COMMANDS.md',
        'QUICKSTART.txt'
    ]
    
    for doc in docs:
        if os.path.exists(doc):
            print(f"✅ {doc} available")
        else:
            print(f"⚠️ {doc} not found")

def main():
    """Run all checks"""
    print("\n")
    print("╔" + "=" * 58 + "╗")
    print("║" + " " * 58 + "║")
    print("║" + "  🎵 Spotify Cookie Checker Discord Bot  🎵".center(58) + "║")
    print("║" + " " * 58 + "║")
    print("║" + "Setup Verification Script".center(58) + "║")
    print("║" + " " * 58 + "║")
    print("╚" + "=" * 58 + "╝")
    
    results = {
        'Python Version': check_python_version(),
        'Dependencies': check_dependencies(),
        'Required Files': check_files(),
        'Configuration': check_configuration()
    }
    
    check_documentation()
    
    # Summary
    print_header("Summary")
    
    all_passed = all(results.values())
    
    for check, passed in results.items():
        status = "✅ PASSED" if passed else "❌ FAILED"
        print(f"{check}: {status}")
    
    print("\n" + "=" * 60)
    
    if all_passed:
        print("🎉 All checks passed! Your bot is ready to run!")
        print("\nNext steps:")
        print("1. Make sure you've configured your bot token")
        print("2. Invite the bot to your Discord server")
        print("3. Run: python bot.py")
        print("\nSee QUICKSTART.txt or SETUP_GUIDE.md for detailed instructions.")
    else:
        print("⚠️ Some checks failed. Please fix the issues above.")
        print("\nFor help:")
        print("- Read README.md for full documentation")
        print("- Check SETUP_GUIDE.md for step-by-step instructions")
        print("- See QUICKSTART.txt for quick start guide")
    
    print("=" * 60 + "\n")

if __name__ == '__main__':
    main()

