import pandas as pd
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

def test_gmail_connection():
    """Test Gmail SMTP connection with App Password"""
    from_email = 'ajaymalleshforhithub@gmail.com'
    password = 'oaatxlobebfapgch'  # App Password without spaces
    
    print("🔍 Testing Gmail SMTP connection...")
    print(f"📧 From: {from_email}")
    print(f"🔑 Using App Password: {password[:4]}****")
    
    try:
        # Test SMTP connection
        print("\n1️⃣ Connecting to Gmail SMTP server...")
        server = smtplib.SMTP('smtp.gmail.com', 587)
        print("✅ SMTP connection established")
        
        print("2️⃣ Starting TLS encryption...")
        server.starttls()
        print("✅ TLS encryption started")
        
        print("3️⃣ Attempting Gmail login...")
        server.login(from_email, password)
        print("✅ Gmail authentication successful!")
        
        server.quit()
        print("✅ Connection test completed successfully!")
        return True
        
    except smtplib.SMTPAuthenticationError as e:
        print(f"❌ Gmail authentication failed: {str(e)}")
        print("💡 Possible solutions:")
        print("   - Check if App Password is correct")
        print("   - Ensure 2-Factor Authentication is enabled")
        print("   - Try generating a new App Password")
        return False
    except Exception as e:
        print(f"❌ Connection failed: {str(e)}")
        return False

def test_send_single_email():
    """Send a test email to verify functionality"""
    from_email = 'ajaymalleshforhithub@gmail.com'
    password = 'oaatxlobebfapgch'  # App Password without spaces
    to_email = 'ajaymalavalli912@gmail.com'  # Test email from your Excel file
    
    print(f"\n📨 Testing email send to: {to_email}")
    
    subject = '🧪 Test Email - Learning Reminder System'
    html_body = """
    <html>
    <body style="font-family: Arial, sans-serif;">
        <h2 style="color: #007bff;">Test Email - Learning Reminder System</h2>
        <p>This is a test email to verify the Learning Completion Reminder System is working.</p>
        <div style="background-color: #f8f9fa; padding: 15px; border-radius: 5px; margin: 15px 0;">
            <p><strong>✅ Gmail App Password Authentication: Working</strong></p>
            <p><strong>📧 SMTP Connection: Successful</strong></p>
            <p><strong>🚀 System Status: Ready to send reminder emails</strong></p>
        </div>
        <p>If you received this email, the system is configured correctly!</p>
    </body>
    </html>
    """
    
    text_body = """
    Test Email - Learning Reminder System
    
    This is a test email to verify the Learning Completion Reminder System is working.
    
    ✅ Gmail App Password Authentication: Working
    📧 SMTP Connection: Successful
    🚀 System Status: Ready to send reminder emails
    
    If you received this email, the system is configured correctly!
    """
    
    try:
        msg = MIMEMultipart('alternative')
        msg['From'] = from_email
        msg['To'] = to_email
        msg['Subject'] = subject
        
        part1 = MIMEText(text_body, 'plain')
        part2 = MIMEText(html_body, 'html')
        
        msg.attach(part1)
        msg.attach(part2)
        
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(from_email, password)
        
        text = msg.as_string()
        server.sendmail(from_email, to_email, text)
        server.quit()
        
        print(f"✅ Test email sent successfully to {to_email}")
        print("📬 Check your inbox (and spam folder) for the test email")
        return True
        
    except Exception as e:
        print(f"❌ Failed to send test email: {str(e)}")
        return False

def test_excel_reading():
    """Test reading the Excel file"""
    print("\n📊 Testing Excel file reading...")
    
    try:
        df = pd.read_excel('test_sample.xlsx')
        print(f"✅ Excel file read successfully")
        print(f"📋 Found {len(df)} rows of data")
        
        print("\n📋 Data Preview:")
        for index, row in df.iterrows():
            email = row.get('Email')
            percentage = row.get('Percentage')
            due_date = row.get('DueDate')
            status = "📧 Will send email" if percentage <= 80 else "✅ Skip (>80%)"
            print(f"   {index+1}. {email}: {percentage}% - {status}")
        
        # Count how many should receive emails
        low_completion = df[df['Percentage'] <= 80]
        print(f"\n🎯 Summary: {len(low_completion)} associates should receive reminder emails")
        
        return True, df
        
    except Exception as e:
        print(f"❌ Excel reading failed: {str(e)}")
        return False, None

if __name__ == "__main__":
    print("=" * 60)
    print("🧪 LEARNING REMINDER SYSTEM - DIAGNOSTIC TEST")
    print("=" * 60)
    
    # Test 1: Excel Reading
    excel_ok, df = test_excel_reading()
    
    # Test 2: Gmail Connection
    gmail_ok = test_gmail_connection()
    
    # Test 3: Send Test Email
    if gmail_ok:
        test_email_ok = test_send_single_email()
    else:
        test_email_ok = False
    
    print("\n" + "=" * 60)
    print("📊 DIAGNOSTIC SUMMARY")
    print("=" * 60)
    print(f"Excel Reading: {'✅ PASS' if excel_ok else '❌ FAIL'}")
    print(f"Gmail Connection: {'✅ PASS' if gmail_ok else '❌ FAIL'}")
    print(f"Test Email Send: {'✅ PASS' if test_email_ok else '❌ FAIL'}")
    
    if excel_ok and gmail_ok and test_email_ok:
        print("\n🎉 All tests passed! The system should work correctly.")
        print("🌐 Try uploading your Excel file through the web interface.")
    else:
        print("\n⚠️ Some tests failed. Please resolve the issues above.")
        print("💡 The most common issue is Gmail authentication.")
