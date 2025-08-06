import smtplib
from email.mime.text import MIMEText
import getpass

def interactive_email_test():
    print("🔍 INTERACTIVE EMAIL TEST")
    print("=" * 40)
    
    # Get email and password from user
    email = input("📧 Enter Gmail address (press Enter for ajaymalleshforgithub@gmail.com): ")
    if not email:
        email = 'ajaymalleshforgithub@gmail.com'
    
    print(f"🔑 Enter App Password for {email}:")
    password = getpass.getpass("Password (hidden): ")
    
    to_email = 'ajaymalavalli912@gmail.com'
    
    print(f"\n🔍 Testing connection...")
    print(f"📧 From: {email}")
    print(f"📬 To: {to_email}")
    print("-" * 40)
    
    try:
        print("1️⃣ Connecting to Gmail SMTP...")
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        print("✅ SMTP connection established")
        
        print("2️⃣ Attempting login...")
        server.login(email, password)
        print("✅ LOGIN SUCCESSFUL!")
        
        print("3️⃣ Sending test email...")
        subject = '✅ SUCCESS - Email Test from Learning Reminder System'
        body = """SUCCESS!

Your Gmail App Password is working correctly!

The Learning Completion Reminder System is now ready to send emails.

Test Details:
- Gmail authentication: ✅ Working
- SMTP connection: ✅ Successful
- Email sending: ✅ Functional

You can now use this system to send learning completion reminders.

Best regards,
Learning Reminder System"""
        
        msg = MIMEText(body)
        msg['Subject'] = subject
        msg['From'] = email
        msg['To'] = to_email
        
        server.send_message(msg)
        server.quit()
        
        print("✅ SUCCESS EMAIL SENT!")
        print("=" * 40)
        print("🎉 CONGRATULATIONS!")
        print("Your Gmail configuration is working perfectly!")
        print(f"📬 Check {to_email} for the success email")
        print("🚀 The system is ready to send learning reminders!")
        
        return True, email, password
        
    except smtplib.SMTPAuthenticationError as e:
        print(f"❌ Authentication failed: {e}")
        print("\n💡 Possible solutions:")
        print("1. Double-check the App Password")
        print("2. Make sure 2-Factor Authentication is enabled")
        print("3. Generate a new App Password")
        print("4. Check if the App Password is expired")
        return False, None, None
        
    except Exception as e:
        print(f"❌ Connection failed: {e}")
        return False, None, None

if __name__ == "__main__":
    success, email, password = interactive_email_test()
    
    if success:
        print("\n" + "=" * 40)
        print("🔧 NEXT STEPS:")
        print("=" * 40)
        print("I can now update the main app with these working credentials.")
        print("The system will be ready to send learning completion reminders.")
        
        update_app = input("\nUpdate the main app with these credentials? (y/n): ")
        if update_app.lower() == 'y':
            print("✅ Ready to update the main application!")
            print(f"Working email: {email}")
            print("Working password: [confirmed working]")
        else:
            print("👍 No problem! You can update manually later.")
    else:
        print("\n" + "=" * 40)
        print("❌ EMAIL SETUP NEEDED")
        print("=" * 40)
        print("Please try again with the correct App Password.")
        print("Make sure to copy it exactly from Google Account settings.")
