import pandas as pd
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
import os

# Use the same credentials as the app
GMAIL_EMAIL = 'ajaymalleshforgithub@gmail.com'
GMAIL_PASSWORD = 'sdzd padn mbgf cdrl'  # App Password with spaces

def send_reminder_email(to_email, due_date, percentage):
    """Same function as in the Flask app"""
    subject = '🚨 Learning Completion Reminder - Action Required'
    
    # Format due date nicely
    try:
        if isinstance(due_date, str):
            formatted_date = due_date
        else:
            formatted_date = due_date.strftime('%B %d, %Y')
    except:
        formatted_date = str(due_date)
    
    # Create HTML email body (simplified for testing)
    html_body = f"""
    <html>
    <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
        <h2 style="color: #d9534f;">🎓 Learning Completion Reminder</h2>
        <p>Dear Associate,</p>
        <p>Current completion: <strong>{percentage}%</strong></p>
        <p>Due date: <strong>{formatted_date}</strong></p>
        <p>Please complete your learning to reach 80% or higher.</p>
        <p>Best regards,<br>Learning & Development Team</p>
    </body>
    </html>
    """
    
    text_body = f"""
    Learning Completion Reminder
    
    Dear Associate,
    Current completion: {percentage}%
    Due date: {formatted_date}
    Please complete your learning to reach 80% or higher.
    
    Best regards,
    Learning & Development Team
    """
    
    try:
        print(f"  🔄 Creating email message...")
        msg = MIMEMultipart('alternative')
        msg['From'] = GMAIL_EMAIL
        msg['To'] = to_email
        msg['Subject'] = subject
        
        # Add both plain text and HTML versions
        part1 = MIMEText(text_body, 'plain')
        part2 = MIMEText(html_body, 'html')
        
        msg.attach(part1)
        msg.attach(part2)
        
        print(f"  🔌 Connecting to Gmail SMTP...")
        # Connect to Gmail SMTP
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(GMAIL_EMAIL, GMAIL_PASSWORD)
        
        print(f"  📤 Sending email...")
        # Send email
        text = msg.as_string()
        server.sendmail(GMAIL_EMAIL, to_email, text)
        server.quit()
        
        print(f"  ✅ Email sent successfully!")
        return True
        
    except Exception as e:
        print(f"  ❌ Failed to send email: {str(e)}")
        return False

def process_excel_and_send_emails(filepath):
    """Same function as in the Flask app"""
    try:
        print(f"\n📂 Processing file: {filepath}")
        df = pd.read_excel(filepath)
        print(f"✅ Excel file read successfully - {len(df)} rows")
        print(f"📋 Columns found: {list(df.columns)}")
        
        # Validate required columns
        required_columns = ['Email', 'DueDate', 'Percentage']
        missing_columns = [col for col in required_columns if col not in df.columns]
        if missing_columns:
            print(f"❌ Missing columns: {missing_columns}")
            return 0, 0, [], f"Missing required columns: {', '.join(missing_columns)}"
        
        print("✅ All required columns found")
        success_count = 0
        total_processed = 0
        failed_emails = []
        
        print(f"\n📊 Processing {len(df)} rows from Excel file...")
        
        for index, row in df.iterrows():
            try:
                email = str(row.get('Email', '')).strip()
                due_date = row.get('DueDate')
                percentage = float(row.get('Percentage', 0))
                
                print(f"\n🔍 Row {index + 1}: {email}, {due_date}, {percentage}%")
                
                if not email or '@' not in email:
                    print(f"❌ Row {index + 1}: Invalid email address: {email}")
                    continue
                
                total_processed += 1
                print(f"✅ Valid email: {email}")
                
                # Only send reminder if completion is 80% or less
                if percentage <= 80:
                    print(f"📧 Sending email to {email} (completion: {percentage}%)")
                    if send_reminder_email(email, due_date, percentage):
                        success_count += 1
                        print(f"✅ Email sent successfully to {email}")
                    else:
                        failed_emails.append(email)
                        print(f"❌ Failed to send email to {email}")
                else:
                    print(f"⏭️ Skipping {email} - completion is {percentage}% (above 80%)")
                    
            except Exception as e:
                print(f"❌ Error processing row {index + 1}: {str(e)}")
                continue
        
        print(f"\n📈 Final Summary:")
        print(f"   - {success_count} emails sent successfully")
        print(f"   - {len(failed_emails)} emails failed")
        print(f"   - {total_processed} total processed")
        return success_count, total_processed, failed_emails, None
        
    except Exception as e:
        print(f"❌ Error reading Excel file: {str(e)}")
        return 0, 0, [], str(e)

if __name__ == "__main__":
    print("🧪 Testing Complete Flask App Logic")
    print("=" * 50)
    
    # Test with the actual file
    success_count, total_processed, failed_emails, error_msg = process_excel_and_send_emails('New test.xlsx')
    
    print(f"\n🎯 RESULTS:")
    if error_msg:
        print(f"❌ Error: {error_msg}")
    elif success_count > 0:
        print(f"✅ SUCCESS! Sent reminder emails to {success_count} out of {total_processed} associates")
        if failed_emails:
            print(f"⚠️ Failed to send to: {', '.join(failed_emails)}")
    else:
        print(f"ℹ️ No reminder emails sent. All associates have completed more than 80% of their learning!")
