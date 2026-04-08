#!/usr/bin/env python3
"""
Google OAuth Setup Helper
Helps diagnose and fix Google Calendar OAuth issues
"""

import os
from pathlib import Path

def check_env_file():
    """Check if .env file has all required Google variables"""
    env_path = Path('.env')

    print("=" * 60)
    print("🔍 Checking Google OAuth Configuration")
    print("=" * 60)

    if not env_path.exists():
        print("❌ .env file not found!")
        print("\n📝 Creating .env file from template...")
        return False

    # Read .env file
    with open(env_path, 'r') as f:
        env_content = f.read()

    required_vars = [
        'GOOGLE_CLIENT_ID',
        'GOOGLE_CLIENT_SECRET',
        'GOOGLE_OAUTH_REDIRECT_URI',
        'GOOGLE_TOKEN_ENCRYPTION_KEY'
    ]

    missing_vars = []
    for var in required_vars:
        if var not in env_content or f'{var}=' not in env_content or 'your-' in env_content.lower() and var in env_content:
            missing_vars.append(var)

    if missing_vars:
        print("\n❌ Missing or not configured Google variables:")
        for var in missing_vars:
            print(f"   - {var}")
        print("\n" + "=" * 60)
        print("📋 SETUP INSTRUCTIONS:")
        print("=" * 60)
        print("\n1️⃣  Go to Google Cloud Console:")
        print("   https://console.cloud.google.com/")

        print("\n2️⃣  Create a new project or select existing one")

        print("\n3️⃣  Enable Google Calendar API:")
        print("   - Go to 'APIs & Services' > 'Library'")
        print("   - Search for 'Google Calendar API'")
        print("   - Click 'Enable'")

        print("\n4️⃣  Create OAuth 2.0 Credentials:")
        print("   - Go to 'APIs & Services' > 'Credentials'")
        print("   - Click 'Create Credentials' > 'OAuth 2.0 Client ID'")
        print("   - Application type: 'Web application'")
        print("   - Name: 'Cycle Syncing Planner'")
        print("   - Authorized redirect URIs: Add these:")
        print("     • http://localhost:5000/oauth2callback")
        print("     • http://127.0.0.1:5000/oauth2callback")

        print("\n5️⃣  Copy your credentials:")
        print("   - Client ID (looks like: xxx.apps.googleusercontent.com)")
        print("   - Client Secret (looks like: GOCSPX-xxx)")

        print("\n6️⃣  Generate encryption key:")
        print("   Run this command:")
        print("   python -c \"from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())\"")

        print("\n7️⃣  Update your .env file with these values:")
        print("   Open .env and add/update:")
        print("\n   GOOGLE_CLIENT_ID=your-client-id.apps.googleusercontent.com")
        print("   GOOGLE_CLIENT_SECRET=GOCSPX-your-secret")
        print("   GOOGLE_OAUTH_REDIRECT_URI=http://localhost:5000/oauth2callback")
        print("   GOOGLE_TOKEN_ENCRYPTION_KEY=your-generated-key")

        print("\n8️⃣  Add test users (during development):")
        print("   - In Google Cloud Console > OAuth consent screen")
        print("   - Add your Gmail address as a test user")

        print("\n" + "=" * 60)
        return False

    print("✅ All required Google variables are present in .env file")
    print("\n⚠️  Common causes of '401: invalid_client' error:")
    print("   1. Client ID or Secret is incorrect")
    print("   2. Redirect URI doesn't match exactly (check for http vs https)")
    print("   3. Your email is not added as a test user in Google Console")
    print("   4. OAuth consent screen not configured")

    print("\n🔧 To verify your setup:")
    print("   1. Double-check credentials in Google Cloud Console")
    print("   2. Make sure redirect URI matches EXACTLY")
    print("   3. Add your email to test users")
    print("   4. Try the connection again")

    return True

def generate_encryption_key():
    """Generate a new Fernet encryption key"""
    try:
        from cryptography.fernet import Fernet
        key = Fernet.generate_key().decode()
        print("\n🔑 Generated Encryption Key:")
        print(f"   {key}")
        print("\n   Add this to your .env file as:")
        print(f"   GOOGLE_TOKEN_ENCRYPTION_KEY={key}")
        return key
    except ImportError:
        print("❌ cryptography package not installed")
        print("   Run: pip install cryptography")
        return None

def main():
    print("\n")
    has_config = check_env_file()

    if not has_config:
        print("\n" + "=" * 60)
        print("🔑 Generate Encryption Key?")
        response = input("Generate encryption key now? (y/n): ").strip().lower()
        if response == 'y':
            generate_encryption_key()

    print("\n" + "=" * 60)
    print("✨ Next Steps:")
    print("=" * 60)
    print("1. Complete the setup instructions above")
    print("2. Update your .env file with real credentials")
    print("3. Restart your Flask application")
    print("4. Try connecting Google Calendar again")
    print("=" * 60)
    print("\n")

if __name__ == '__main__':
    main()
