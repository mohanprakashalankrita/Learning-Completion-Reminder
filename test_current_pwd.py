import smtplib
from email.mime.text import MIMEText

def test_current_password():
    # Test the exact password format from the working app
    email = 'ajaymalleshforgithub@gmail.com'
    password = 'szdz padn mbgf cdrl'  # Current password in app
    
    print("🔍 Testing current app password...")
    print(f"Email: {email}")
    print(f"Password: {password}")
    
    try:
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(email, password)
        print("✅ Login successful with current password!")
        server.quit()
        return True
    except Exception as e:
        print(f"❌ Login failed: {e}")
        
        # Try the original format with spaces removed
        password_corrected = 'szdz padn mbgf cdrl'  # sdzd padn mbgf cdrl -> szdzpadnmbgfcdrl
        print(f"\n🔄 Trying corrected format: {password_corrected}")
        
        try:
            server = smtplib.SMTP('smtp.gmail.com', 587)
            server.starttls()
            server.login(email, password_corrected)
            print("✅ Login successful with corrected password!")
            server.quit()
            return True, password_corrected
        except Exception as e2:
            print(f"❌ Still failed: {e2}")
            return False
    
    return False

if __name__ == "__main__":
    test_current_password()
