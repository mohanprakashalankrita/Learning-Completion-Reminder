# Learning Completion Reminder System

A web application that sends email reminders to associates who haven't completed their learning assignments using secure Gmail OAuth2 authentication.

## Features

- Upload Excel files with learning completion data
- Automatically sends reminder emails to associates with ≤80% completion
- Professional HTML email templates with completion status and due dates
- **Secure OAuth2 authentication** (no passwords in code)
- User-friendly web interface with error handling and validation

## Setup Instructions

### 1. Install Python
Download and install Python from https://python.org (Python 3.7 or newer required)

### 2. Install Required Packages
```bash
py -m pip install -r requirements.txt
```

### 3. Set up Google OAuth2 (IMPORTANT!)

**Follow the detailed guide in `OAUTH_SETUP.md`** - This step is crucial for email functionality.

Quick summary:
1. Create a Google Cloud project
2. Enable Gmail API
3. Create OAuth2 credentials
4. Download `credentials.json` to your project folder

### 4. Run the Application
```bash
py app.py
```

### 5. Access the Web App
Open your browser and go to: **http://localhost:5000**

## Excel File Format

Your Excel file must contain exactly these columns:

| Column | Description | Example |
|--------|-------------|---------|
| Email | Associate's email address | john.doe@company.com |
| DueDate | Learning completion due date | 2025-08-15 |
| Percentage | Current completion percentage | 75 |

## First Time Setup

1. **Create sample data**: Run `py create_sample.py`
2. **First upload**: When you upload a file for the first time, a browser window will open
3. **Authentication**: Sign in with `ajaymalleshforhithub@gmail.com`
4. **Grant permissions**: Allow the app to send emails on your behalf
5. **Automatic tokens**: The app saves authentication tokens for future use

## How It Works

1. Upload an Excel file with learning data
2. System processes each row and validates data
3. Associates with ≤80% completion receive professional reminder emails
4. Associates with >80% completion are automatically skipped
5. You get a detailed summary of emails sent

## Email Content Features

✅ **Professional HTML formatting** with colors and icons  
✅ **Completion percentage** prominently displayed  
✅ **Due date** clearly highlighted  
✅ **Call-to-action** messaging  
✅ **Both HTML and plain text** versions  
✅ **Company branding** ready template  

## Security & Privacy

✅ **OAuth2 authentication** - no passwords stored  
✅ **Secure token management** - tokens encrypted and stored locally  
✅ **Revocable access** - can be disabled anytime in Google account  
✅ **Gmail API** - more reliable than SMTP  
✅ **Rate limiting** - respects Gmail sending limits  

## Troubleshooting

### Email Issues
- **"Authentication failed"**: Follow `OAUTH_SETUP.md` to configure OAuth2
- **"Access blocked"**: Add your email as test user in Google Cloud Console
- **"Gmail API not enabled"**: Enable Gmail API in Google Cloud Console

### File Issues
- **"Invalid file format"**: Only .xlsx and .xls files accepted
- **"Missing columns"**: Ensure columns are named exactly: Email, DueDate, Percentage
- **"No emails sent"**: Check if all associates have >80% completion

### Python Issues
- **"Python not found"**: Use `py` instead of `python` on Windows
- **"Module not found"**: Run `py -m pip install -r requirements.txt`

## Production Deployment

For production use, consider:
- Using environment variables for sensitive configuration
- Implementing user authentication for the web interface
- Adding logging and monitoring
- Setting up proper error handling and notifications
- Using a production WSGI server like Gunicorn

## Files Overview

- `app.py` - Main Flask web application
- `gmail_oauth.py` - Gmail OAuth2 authentication handler  
- `requirements.txt` - Python dependencies
- `create_sample.py` - Creates sample Excel data for testing
- `OAUTH_SETUP.md` - Detailed OAuth2 setup guide
- `credentials.json` - OAuth2 credentials (you need to create this)
- `token.json` - Authentication tokens (auto-generated)
