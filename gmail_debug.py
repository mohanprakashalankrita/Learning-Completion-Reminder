import smtplib
from email.mime.text import MIMEText

def test_gmail_with_debug():
    from_email = 'ajaymalleshforhithub@gmail.com'
    password = 'oaatxlobebfapgch'
    to_email = 'ajaymalavalli912@gmail.com'
    
    print("🔍 Detailed Gmail Authentication Test")
    print(f"📧 Email: {from_email}")
    print(f"🔑 App Password: {password}")
    print(f"📬 Test recipient: {to_email}")
    print("-" * 50)
    
    try:
        print("1️⃣ Creating SMTP connection...")
        server = smtplib.SMTP('smtp.gmail.com', 587)
        print("✅ SMTP connection created")
        
        print("2️⃣ Starting TLS...")
        server.starttls()
        print("✅ TLS started")
        
        print("3️⃣ Attempting login...")
        server.login(from_email, password)
        print("✅ Login successful!")
        
        # Try sending a simple test email
        print("4️⃣ Sending test email...")
        msg = MIMEText("Test email from Learning Reminder System")
        msg['Subject'] = 'Test Email - Gmail Working'
        msg['From'] = from_email
        msg['To'] = to_email
        
        server.send_message(msg)
        print("✅ Test email sent successfully!")
        
        server.quit()
        print("✅ Connection closed")
        
        print("\n🎉 SUCCESS: Gmail is working correctly!")
        return True
        
    except smtplib.SMTPAuthenticationError as e:
        print(f"❌ Authentication Error: {e}")
        print("\n🔧 Troubleshooting Steps:")
        print("1. Go to https://myaccount.google.com/security")
        print("2. Make sure 2-Step Verification is ON")
        print("3. Go to App Passwords")
        print("4. Generate a new App Password for 'Mail'")
        print("5. Use the new 16-character password (without spaces)")
        return False
        
    except smtplib.SMTPException as e:
        print(f"❌ SMTP Error: {e}")
        return False
        
    except Exception as e:
        print(f"❌ Unexpected Error: {e}")
        return False

if __name__ == "__main__":
    success = test_gmail_with_debug()
    
    if not success:
        print("\n" + "=" * 50)
        print("🔄 ALTERNATIVE SOLUTIONS:")
        print("=" * 50)
        print("1. Generate a NEW Gmail App Password")
        print("2. Try using Outlook/Hotmail instead")
        print("3. Use a different Gmail account")
        print("4. Check if account has any security restrictions")
        print("\nWhich option would you like to try?")
