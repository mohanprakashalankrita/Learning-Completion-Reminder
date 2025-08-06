import smtplib

email = 'ajaymalleshforgithub@gmail.com'
password = 'szdzpadnmbgfcdrl'  # sdzd padn mbgf cdrl without spaces

print(f"Testing: {email}")
print(f"Password: {password}")

try:
    server = smtplib.SMTP('smtp.gmail.com', 587)
    server.starttls()
    server.login(email, password)
    print("✅ SUCCESS!")
    server.quit()
except Exception as e:
    print(f"❌ FAILED: {e}")
    print("\nPlease double-check the App Password format.")
    print("It should be exactly: sdzd padn mbgf cdrl")
    print("Without spaces: szdzpadnmbgfcdrl")
