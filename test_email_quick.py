import smtplib
from email.mime.text import MIMEText

def test_email_quick():
    print("🧪 QUICK EMAIL TEST")
    print("=" * 30)
    
    # Get credentials from user
    email = input("📧 Enter Gmail address: ") or "ajaymalleshforhithub@gmail.com"
    password = input("🔑 Enter App Password (16 chars): ")
    to_email = input("📬 Send test to (press Enter for ajaymalavalli912@gmail.com): ") or "ajaymalavalli912@gmail.com"
    
    print("\n🔍 Testing connection...")
    print(f"From: {email}")
    print(f"To: {to_email}")
    print(f"Password: {'*' * len(password)}")
    print("-" * 30)
    
    try:
        # Test connection
        print("1️⃣ Connecting to Gmail...")
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        print("✅ Connected")
        
        print("2️⃣ Logging in...")
        server.login(email, password)
        print("✅ Login successful")
        
        print("3️⃣ Sending test email...")
        msg = MIMEText("🎉 SUCCESS! Your email configuration is working perfectly!\n\nThe Learning Completion Reminder System is ready to send emails.")
        msg['Subject'] = '✅ Email Test Successful - Learning Reminder System'
        msg['From'] = email
        msg['To'] = to_email
        
        server.send_message(msg)
        server.quit()
        print("✅ Test email sent!")
        
        print("\n🎉 SUCCESS!")
        print("=" * 30)
        print("Your email configuration is working!")
        print("You can now use this App Password in the main application.")
        print("\nTo update the main app:")
        print(f"1. Use email: {email}")
        print(f"2. Use password: {password}")
        
        return True, email, password
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        print("\n💡 Try:")
        print("1. Double-check the App Password")
        print("2. Make sure 2-Factor Auth is enabled")
        print("3. Generate a new App Password")
        return False, None, None

if __name__ == "__main__":
    success, email, password = test_email_quick()
    
    if success:
        print(f"\n🔧 UPDATE COMMANDS:")
        print("To update the working app with these credentials:")
        print(f"Email: {email}")
        print(f"Password: {password}")
        
        # Offer to create a working version
        update = input("\nWould you like me to create a working version with these credentials? (y/n): ")
        if update.lower() == 'y':
            print("✅ I'll update the app with your working credentials!")
        else:
            print("👍 No problem! You can update it manually later.")
    else:
        print("\n📝 Please try the setup steps again or choose a different email option.")
