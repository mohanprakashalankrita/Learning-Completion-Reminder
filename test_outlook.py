import smtplib
from email.mime.text import MIMEText

def test_outlook_connection():
    from_email = 'ajaytestforappremainder@outlook.com'
    password = 'test@outlook'
    to_email = 'ajaymalavalli912@gmail.com'
    
    print("🔍 Testing Outlook SMTP Connection")
    print(f"📧 From: {from_email}")
    print(f"📬 To: {to_email}")
    print(f"🔑 Password: {'*' * len(password)}")
    print("-" * 50)
    
    try:
        print("1️⃣ Connecting to Outlook SMTP server...")
        server = smtplib.SMTP('smtp-mail.outlook.com', 587)
        print("✅ SMTP connection established")
        
        print("2️⃣ Starting TLS encryption...")
        server.starttls()
        print("✅ TLS encryption started")
        
        print("3️⃣ Attempting Outlook login...")
        server.login(from_email, password)
        print("✅ Outlook authentication successful!")
        
        print("4️⃣ Sending test email...")
        subject = '🧪 Test Email - Learning Reminder System (Outlook)'
        body = """
        Test Email - Learning Reminder System
        
        This is a test email to verify that the Outlook email configuration is working correctly.
        
        ✅ Outlook SMTP: Working
        ✅ Authentication: Successful
        ✅ Email Sending: Functional
        
        The Learning Completion Reminder System is ready to send reminder emails!
        
        Best regards,
        Learning & Development Team
        """
        
        msg = MIMEText(body)
        msg['Subject'] = subject
        msg['From'] = from_email
        msg['To'] = to_email
        
        server.send_message(msg)
        print("✅ Test email sent successfully!")
        
        server.quit()
        print("✅ Connection closed")
        
        print("\n🎉 SUCCESS: Outlook email is working correctly!")
        print(f"📬 Check {to_email} for the test email")
        return True
        
    except smtplib.SMTPAuthenticationError as e:
        print(f"❌ Authentication failed: {e}")
        print("\n💡 Possible solutions:")
        print("1. Check if email and password are correct")
        print("2. Make sure the account is not locked")
        print("3. Try signing into Outlook webmail to verify credentials")
        return False
        
    except Exception as e:
        print(f"❌ Connection failed: {e}")
        return False

if __name__ == "__main__":
    success = test_outlook_connection()
    
    if success:
        print("\n" + "=" * 50)
        print("🚀 READY TO USE!")
        print("=" * 50)
        print("The Learning Reminder System is configured and ready.")
        print("You can now run: py app_multi_email.py")
        print("And upload your Excel file to send reminder emails.")
    else:
        print("\n" + "=" * 50)
        print("❌ OUTLOOK SETUP NEEDED")
        print("=" * 50)
        print("Please verify your Outlook credentials and try again.")
