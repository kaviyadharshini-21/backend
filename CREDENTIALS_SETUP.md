# Credentials Setup Guide

## Security Notice
⚠️ **IMPORTANT**: Never commit actual credentials to version control. The sensitive files have been removed from this repository and added to `.gitignore`.

## Required Credentials

### 1. Google OAuth Credentials
To use Google Calendar integration, you need to set up OAuth credentials:

1. Go to the [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select an existing one
3. Enable the Google Calendar API
4. Go to "Credentials" → "Create Credentials" → "OAuth 2.0 Client IDs"
5. Choose "Desktop application" as the application type
6. Download the JSON file

### 2. Setting Up Credentials File
1. Copy `credentials_file.json.template` to `credentials_file.json`
2. Replace the placeholder values with your actual Google OAuth credentials:
   - `YOUR_CLIENT_ID`: Your Google OAuth client ID
   - `YOUR_PROJECT_ID`: Your Google Cloud project ID
   - `YOUR_CLIENT_SECRET`: Your Google OAuth client secret

### 3. Environment Variables
Create a `.env` file in the root directory with the following variables:

```env
# API Keys
GROK_API_KEY=your_grok_api_key_here
GOOGLE_API_KEY=your_google_api_key_here
GEMINI_API_KEY=your_gemini_api_key_here

# Email Configuration
EMAIL_SERVER=your_email_server
EMAIL_USERNAME=your_email_username
EMAIL_PASSWORD=your_email_password
EMAIL_PORT=your_email_port

# IMAP Configuration (optional, defaults to email settings)
IMAP_USERNAME=your_imap_username
IMAP_PASSWORD=your_imap_password
IMAP_SERVER=imap.gmail.com
IMAP_PORT=993

# Google Calendar Configuration (optional, uses defaults)
GOOGLE_CALENDAR_CREDENTIALS_FILE=credentials_file.json
GOOGLE_CALENDAR_TOKEN_FILE=token.pickle
SCOPES=https://www.googleapis.com/auth/calendar
```

## First Run
When you run the application for the first time:
1. The application will create `token.pickle` automatically after OAuth authentication
2. This file will be ignored by git and should not be committed

## Security Best Practices
- Keep your `.env` file secure and never commit it
- Regularly rotate your API keys and OAuth credentials
- Use environment variables for all sensitive configuration
- Consider using a secrets management service for production deployments
