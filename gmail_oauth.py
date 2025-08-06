import base64
import json
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

# Gmail API scope
SCOPES = ['https://www.googleapis.com/auth/gmail.send']

class GmailOAuth2:
    def __init__(self):
        self.service = None
        self.setup_credentials()
    
    def setup_credentials(self):
        """Set up OAuth2 credentials for Gmail API"""
        creds = None
        
        # The file token.json stores the user's access and refresh tokens.
        if os.path.exists('token.json'):
            creds = Credentials.from_authorized_user_file('token.json', SCOPES)
        
        # If there are no (valid) credentials available, let the user log in.
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                # Create credentials.json file with OAuth2 client configuration
                self.create_credentials_file()
                flow = InstalledAppFlow.from_client_secrets_file('credentials.json', SCOPES)
                creds = flow.run_local_server(port=0)
            
            # Save the credentials for the next run
            with open('token.json', 'w') as token:
                token.write(creds.to_json())
        
        try:
            self.service = build('gmail', 'v1', credentials=creds)
            print("✓ Gmail OAuth2 authentication successful")
        except HttpError as error:
            print(f'✗ Gmail API error: {error}')
            return False
        
        return True
    
    def create_credentials_file(self):
        """Create credentials.json file with OAuth2 client configuration"""
        # This is a sample configuration - you'll need to replace with actual values
        # from Google Cloud Console
        credentials_data = {
            "installed": {
                "client_id": "YOUR_CLIENT_ID.apps.googleusercontent.com",
                "project_id": "your-project-id",
                "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                "token_uri": "https://oauth2.googleapis.com/token",
                "auth_provider_x509_cert_url": "https://www.googleapis.com/oauth2/v1/certs",
                "client_secret": "YOUR_CLIENT_SECRET",
                "redirect_uris": ["http://localhost"]
            }
        }
        
        with open('credentials.json', 'w') as f:
            json.dump(credentials_data, f, indent=2)
        
        print("⚠️  Created template credentials.json file")
        print("⚠️  You need to update it with your actual Google Cloud Console credentials")
    
    def send_email(self, to_email, subject, html_content, text_content):
        """Send email using Gmail API"""
        try:
            message = MIMEMultipart('alternative')
            message['to'] = to_email
            message['from'] = 'ajaymalleshforhithub@gmail.com'
            message['subject'] = subject
            
            # Add both plain text and HTML versions
            part1 = MIMEText(text_content, 'plain')
            part2 = MIMEText(html_content, 'html')
            
            message.attach(part1)
            message.attach(part2)
            
            # Encode the message
            raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode()
            
            send_message = self.service.users().messages().send(
                userId="me", 
                body={'raw': raw_message}
            ).execute()
            
            print(f'✓ Message sent successfully. Message Id: {send_message["id"]}')
            return True
            
        except HttpError as error:
            print(f'✗ Gmail API error: {error}')
            return False
        except Exception as e:
            print(f'✗ Unexpected error: {str(e)}')
            return False
