"""
Quick test script to verify Google Calendar integration setup

Run with: python test_google_setup.py
"""

import os
import sys
from dotenv import load_dotenv

def test_environment_variables():
    """Check if required environment variables are set"""
    print("\n" + "="*50)
    print("Testing Environment Variables")
    print("="*50 + "\n")

    load_dotenv()

    required_vars = [
        'SECRET_KEY',
        'GOOGLE_CLIENT_ID',
        'GOOGLE_CLIENT_SECRET',
        'GOOGLE_OAUTH_REDIRECT_URI',
        'GOOGLE_TOKEN_ENCRYPTION_KEY'
    ]

    all_set = True
    for var in required_vars:
        value = os.getenv(var)
        if value:
            if 'SECRET' in var or 'KEY' in var:
                display = value[:10] + "..." if len(value) > 10 else value
            else:
                display = value
            print(f"✓ {var}: {display}")
        else:
            print(f"✗ {var}: NOT SET")
            all_set = False

    return all_set


def test_encryption_key():
    """Verify encryption key is valid Fernet key"""
    print("\n" + "="*50)
    print("Testing Encryption Key")
    print("="*50 + "\n")

    try:
        from cryptography.fernet import Fernet
        key = os.getenv('GOOGLE_TOKEN_ENCRYPTION_KEY')
        if not key:
            print("✗ Encryption key not set")
            return False

        # Try to create cipher
        cipher = Fernet(key.encode())

        # Test encryption/decryption
        test_string = "test_token"
        encrypted = cipher.encrypt(test_string.encode())
        decrypted = cipher.decrypt(encrypted).decode()

        if decrypted == test_string:
            print("✓ Encryption key is valid")
            print("✓ Encryption/decryption working")
            return True
        else:
            print("✗ Encryption test failed")
            return False

    except Exception as e:
        print(f"✗ Encryption key error: {e}")
        return False


def test_database_models():
    """Check if database models are accessible"""
    print("\n" + "="*50)
    print("Testing Database Models")
    print("="*50 + "\n")

    try:
        from database.models import db, User, CycleData, GoogleCalendarAuth, CalendarEvent
        print("✓ All models imported successfully")
        print("  - User")
        print("  - CycleData")
        print("  - GoogleCalendarAuth")
        print("  - CalendarEvent")
        return True
    except ImportError as e:
        print(f"✗ Model import error: {e}")
        return False


def test_google_service():
    """Check if Google Calendar service is accessible"""
    print("\n" + "="*50)
    print("Testing Google Calendar Service")
    print("="*50 + "\n")

    try:
        from modules.google_calendar_service import (
            get_oauth_flow,
            get_authorization_url,
            exchange_code_for_tokens,
            sync_events_from_google,
            sync_events_to_google
        )
        print("✓ All service functions imported")
        print("  - get_oauth_flow")
        print("  - get_authorization_url")
        print("  - exchange_code_for_tokens")
        print("  - sync_events_from_google")
        print("  - sync_events_to_google")
        return True
    except ImportError as e:
        print(f"✗ Service import error: {e}")
        return False


def test_google_dependencies():
    """Check if Google API libraries are installed"""
    print("\n" + "="*50)
    print("Testing Google API Dependencies")
    print("="*50 + "\n")

    dependencies = [
        ('google.auth', 'google-auth'),
        ('google_auth_oauthlib.flow', 'google-auth-oauthlib'),
        ('googleapiclient.discovery', 'google-api-python-client'),
        ('cryptography', 'cryptography')
    ]

    all_installed = True
    for module, package in dependencies:
        try:
            __import__(module)
            print(f"✓ {package} installed")
        except ImportError:
            print(f"✗ {package} NOT installed")
            all_installed = False

    return all_installed


def test_oauth_flow_creation():
    """Test if OAuth flow can be created"""
    print("\n" + "="*50)
    print("Testing OAuth Flow Creation")
    print("="*50 + "\n")

    try:
        from modules.google_calendar_service import get_oauth_flow

        # Try to create flow
        flow = get_oauth_flow()

        if flow:
            print("✓ OAuth flow created successfully")
            print(f"✓ Client ID: {flow.client_config['client_id'][:20]}...")
            print(f"✓ Redirect URI: {flow.redirect_uri}")
            return True
        else:
            print("✗ OAuth flow is None")
            return False

    except Exception as e:
        print(f"✗ OAuth flow creation error: {e}")
        print("\nMake sure:")
        print("  - GOOGLE_CLIENT_ID is set correctly")
        print("  - GOOGLE_CLIENT_SECRET is set correctly")
        print("  - GOOGLE_OAUTH_REDIRECT_URI is set correctly")
        return False


def run_all_tests():
    """Run all tests and report results"""
    print("\n" + "="*70)
    print("Google Calendar Integration - Setup Verification")
    print("="*70)

    results = {
        'Environment Variables': test_environment_variables(),
        'Encryption Key': test_encryption_key(),
        'Database Models': test_database_models(),
        'Google Calendar Service': test_google_service(),
        'Google API Dependencies': test_google_dependencies(),
        'OAuth Flow Creation': test_oauth_flow_creation()
    }

    print("\n" + "="*70)
    print("Test Results Summary")
    print("="*70 + "\n")

    for test_name, passed in results.items():
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"{status} - {test_name}")

    all_passed = all(results.values())

    print("\n" + "="*70)
    if all_passed:
        print("✅ All tests passed! You're ready to use Google Calendar integration.")
        print("\nNext steps:")
        print("1. Run: python app.py")
        print("2. Navigate to: http://localhost:5000/settings")
        print("3. Click 'Connect Google Calendar'")
        print("4. Authorize the app")
        print("5. Start syncing!")
    else:
        print("❌ Some tests failed. Please fix the issues above.")
        print("\nRefer to:")
        print("- GOOGLE_CALENDAR_SETUP.md for Google Cloud setup")
        print("- .env.example for environment variable configuration")
        print("- requirements.txt for dependencies")
    print("="*70 + "\n")

    return all_passed


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
