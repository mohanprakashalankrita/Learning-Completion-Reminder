import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime

# Test email sending directly
GMAIL_EMAIL = 'ajaymalleshforgithub@gmail.com'
GMAIL_PASSWORD = 'sdzd padn mbgf cdrl'  # App Password with spaces

def test_send_email():
    """Test sending an email directly"""
    to_email = 'ajaymalavalli912@gmail.com'  # First email from our test data
    subject = '🚨 Learning Completion Reminder - Test'
    
    html_body = """
    <html>
    <body style="font-family: Arial, sans-serif;">
        <h2>🎓 Learning Completion Reminder - TEST</h2>
        <p>This is a test email from the Learning Completion Reminder System!</p>
        <p><strong>Test Status:</strong> If you receive this email, the system is working correctly!</p>
    </body>
    </html>
    """
    
    text_body = """
    Learning Completion Reminder - TEST
    
    This is a test email from the Learning Completion Reminder System!
    
    Test Status: If you receive this email, the system is working correctly!
    """
    
    try:
        print(f"🔄 Attempting to send test email to {to_email}...")
        print(f"📧 From: {GMAIL_EMAIL}")
        print(f"🔐 Password: {'*' * len(GMAIL_PASSWORD)} (length: {len(GMAIL_PASSWORD)})")
        
        msg = MIMEMultipart('alternative')
        msg['From'] = GMAIL_EMAIL
        msg['To'] = to_email
        msg['Subject'] = subject
        
        # Add both plain text and HTML versions
        part1 = MIMEText(text_body, 'plain')
        part2 = MIMEText(html_body, 'html')
        
        msg.attach(part1)
        msg.attach(part2)
        
        # Connect to Gmail SMTP
        print("🔌 Connecting to Gmail SMTP server...")
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        print("🔐 Starting TLS encryption...")
        
        print("🔑 Attempting login...")
        server.login(GMAIL_EMAIL, GMAIL_PASSWORD)
        print("✅ Login successful!")
        
        # Send email
        print("📤 Sending email...")
        text = msg.as_string()
        server.sendmail(GMAIL_EMAIL, to_email, text)
        server.quit()
        
        print(f"✅ SUCCESS! Test email sent to {to_email}")
        return True
        
    except Exception as e:
        print(f"❌ FAILED to send email: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("🧪 Testing Email Sending Function")
    print("=" * 50)
    test_send_email()
