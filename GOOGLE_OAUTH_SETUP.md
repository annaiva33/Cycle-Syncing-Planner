# Google Calendar Integration Setup Guide

This guide will walk you through setting up Google Calendar integration for your Cycle Syncing Planner.

## Prerequisites
- A Google account
- Access to Google Cloud Console

## Step-by-Step Instructions

### 1. Create a Google Cloud Project

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Click on the project dropdown (top left, next to "Google Cloud")
3. Click "New Project"
4. Name your project (e.g., "Cycle Syncing Planner")
5. Click "Create"

### 2. Enable Google Calendar API

1. In your project, go to "APIs & Services" > "Library"
2. Search for "Google Calendar API"
3. Click on "Google Calendar API"
4. Click "Enable"

### 3. Configure OAuth Consent Screen

1. Go to "APIs & Services" > "OAuth consent screen"
2. Choose "External" user type (unless you have Google Workspace)
3. Click "Create"
4. Fill in the required fields:
   - **App name**: Cycle Syncing Planner
   - **User support email**: Your email
   - **Developer contact information**: Your email
5. Click "Save and Continue"
6. On the "Scopes" page, click "Save and Continue" (we'll add scopes in credentials)
7. On the "Test users" page, add your email address
8. Click "Save and Continue"

### 4. Create OAuth 2.0 Credentials

1. Go to "APIs & Services" > "Credentials"
2. Click "Create Credentials" > "OAuth client ID"
3. Choose "Web application"
4. Name it (e.g., "Cycle Planner Web Client")
5. Under "Authorized redirect URIs", add:
   ```
   http://localhost:5000/oauth2callback
   ```
6. Click "Create"
7. **IMPORTANT**: Copy your Client ID and Client Secret (you'll need these)

### 5. Update Your .env File

1. Open the `.env` file in the `cycle-syncing-planner` directory
2. Replace the placeholders with your actual credentials:

```env
GOOGLE_CLIENT_ID=your-actual-client-id-from-step-4
GOOGLE_CLIENT_SECRET=your-actual-client-secret-from-step-4
GOOGLE_OAUTH_REDIRECT_URI=http://localhost:5000/oauth2callback
```

### 6. Generate Encryption Key

Run this command to generate a secure encryption key:

```bash
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

Copy the output and add it to your `.env` file:

```env
ENCRYPTION_KEY=your-generated-encryption-key
```

### 7. Restart Your Application

```bash
python app.py
```

### 8. Connect Google Calendar

1. Open your browser to http://localhost:5000
2. Log in to your account
3. Go to Settings
4. Click "Connect Google Calendar"
5. You'll be redirected to Google to authorize the app
6. Grant the requested permissions
7. You'll be redirected back to your app with a success message

## Troubleshooting

### Error: "redirect_uri_mismatch"
- Make sure the redirect URI in your Google Cloud Console exactly matches: `http://localhost:5000/oauth2callback`
- Check for extra spaces or typos

### Error: "invalid_client"
- Verify your Client ID and Client Secret are correctly copied to `.env`
- Make sure there are no extra quotes or spaces
- Restart the Flask app after updating `.env`

### Error: "Access blocked: This app's request is invalid"
- Complete the OAuth consent screen configuration
- Add your email as a test user
- Make sure Google Calendar API is enabled

### Events Not Syncing
- Check that you've granted calendar permissions during authorization
- Try clicking "Sync Now" in Settings
- Check browser console for error messages

## Security Notes

- Never commit your `.env` file to version control
- Keep your Client Secret confidential
- The encryption key protects your Google tokens in the database
- Tokens are automatically refreshed when they expire

## What Gets Synced

Once connected:
- ✅ Events you create in the app sync to Google Calendar
- ✅ Events from Google Calendar appear in the app
- ✅ Updates to events sync in both directions
- ✅ Deleting events works in both directions

## Disconnecting

To disconnect Google Calendar:
1. Go to Settings
2. Click "Disconnect Google Calendar"
3. Your events will remain in both calendars
4. Two-way sync will stop

You can also revoke access from [Google Account Permissions](https://myaccount.google.com/permissions).
