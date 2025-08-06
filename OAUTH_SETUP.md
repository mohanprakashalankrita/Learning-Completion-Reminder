# Gmail OAuth2 Setup Guide

## Step 1: Create Google Cloud Project

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select an existing one
3. Enable the Gmail API:
   - Go to "APIs & Services" > "Library"
   - Search for "Gmail API"
   - Click "Enable"

## Step 2: Create OAuth2 Credentials

1. Go to "APIs & Services" > "Credentials"
2. Click "Create Credentials" > "OAuth client ID"
3. If prompted, configure the OAuth consent screen:
   - Choose "External" for user type
   - Fill in required fields (App name, User support email, Developer contact)
   - Add your email to test users
4. For Application type, choose "Desktop application"
5. Give it a name (e.g., "Learning Reminder App")
6. Click "Create"

## Step 3: Download Credentials

1. Click the download button next to your OAuth client ID
2. Save the file as `credentials.json` in your project folder
3. The file should look like this:

```json
{
  "installed": {
    "client_id": "your-client-id.apps.googleusercontent.com",
    "project_id": "your-project-id",
    "auth_uri": "https://accounts.google.com/o/oauth2/auth",
    "token_uri": "https://oauth2.googleapis.com/token",
    "auth_provider_x509_cert_url": "https://www.googleapis.com/oauth2/v1/certs",
    "client_secret": "your-client-secret",
    "redirect_uris": ["http://localhost"]
  }
}
```

## Step 4: First Run Authentication

1. Install the new requirements: `pip install -r requirements.txt`
2. Run the app: `python app.py`
3. When you first upload a file, it will:
   - Open a browser window for Google authentication
   - Ask you to sign in with `ajaymalleshforhithub@gmail.com`
   - Grant permissions to send emails
   - Save authentication tokens for future use

## Step 5: Test the Application

Upload your Excel file and the system will:
- Use secure OAuth2 authentication
- Send emails through Gmail API (more reliable than SMTP)
- Save tokens so you don't need to re-authenticate each time

## Troubleshooting

- **"Access blocked"**: Make sure to add your email as a test user in OAuth consent screen
- **"Invalid credentials"**: Check that credentials.json is properly formatted
- **"Gmail API not enabled"**: Enable Gmail API in Google Cloud Console

## Security Benefits

✅ No passwords stored in code  
✅ Uses secure OAuth2 tokens  
✅ Tokens can be revoked anytime  
✅ More reliable than SMTP  
✅ Better rate limiting and error handling  
