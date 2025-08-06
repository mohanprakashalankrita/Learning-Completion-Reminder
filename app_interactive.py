from flask import Flask, request, render_template_string, redirect, url_for, flash
import pandas as pd
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
import os

app = Flask(__name__)
app.secret_key = 'supersecretkey'

UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Gmail credentials - you can update these
GMAIL_EMAIL = 'ajaymalleshforgithub@gmail.com'
GMAIL_PASSWORD = ''  # Will be set when app starts

HTML_FORM = '''
<!doctype html>
<html>
<head>
    <title>Learning Completion Reminder System</title>
    <style>
        body { font-family: Arial, sans-serif; max-width: 800px; margin: 50px auto; padding: 20px; }
        .container { background: #f9f9f9; padding: 30px; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
        h1 { color: #333; text-align: center; }
        .upload-form { text-align: center; margin: 30px 0; }
        input[type="file"] { margin: 10px; padding: 10px; }
        input[type="submit"] { background: #007bff; color: white; padding: 12px 24px; border: none; border-radius: 5px; cursor: pointer; }
        input[type="submit"]:hover { background: #0056b3; }
        .messages { margin: 20px 0; }
        .success { color: green; background: #d4edda; padding: 15px; border-radius: 5px; margin: 10px 0; }
        .error { color: red; background: #f8d7da; padding: 15px; border-radius: 5px; margin: 10px 0; }
        .info { background: #d1ecf1; padding: 15px; border-radius: 5px; margin: 20px 0; }
        .working { background: #d4edda; padding: 15px; border-radius: 5px; margin: 20px 0; color: #155724; }
    </style>
</head>
<body>
    <div class="container">
        <h1>🎓 Learning Completion Reminder System</h1>
        
        <div class="working">
            <strong>✅ EMAIL STATUS:</strong><br>
            📧 <strong>Gmail:</strong> ajaymalleshforgithub@gmail.com<br>
            🔐 <strong>Password:</strong> {{ 'Configured ✅' if password_set else 'Not Set ❌' }}<br>
            📊 <strong>Logic:</strong> Sends emails to associates with ≤80% completion<br>
            🚀 <strong>Ready:</strong> {{ 'Yes! Upload Excel file' if password_set else 'Set password first' }}
        </div>
        
        <div class="info">
            <strong>📋 Instructions:</strong>
            <ul>
                <li>Upload an Excel file with columns: <strong>Email</strong>, <strong>DueDate</strong>, <strong>Percentage</strong></li>
                <li>Only associates with completion ≤ 80% will receive reminder emails</li>
                <li>Associates with >80% completion will be skipped automatically</li>
                <li>Date format: YYYY-MM-DD (e.g., 2025-08-15)</li>
                <li>💡 <strong>Tip:</strong> Use <strong>test_sample.xlsx</strong> for testing</li>
            </ul>
        </div>
        
        <form method=post enctype=multipart/form-data class="upload-form">
            <input type=file name=file accept=".xlsx,.xls" required>
            <br><br>
            <input type=submit value="📤 Upload and Send Reminder Emails">
        </form>
        
        {% with messages = get_flashed_messages() %}
            {% if messages %}
                <div class="messages">
                {% for message in messages %}
                    <div class="{{ 'success' if 'sent' in message.lower() or 'success' in message.lower() else 'error' }}">{{ message|safe }}</div>
                {% endfor %}
                </div>
            {% endif %}
        {% endwith %}
    </div>
</body>
</html>
'''

@app.route('/', methods=['GET', 'POST'])
def upload_file():
    if request.method == 'POST':
        if not GMAIL_PASSWORD:
            flash('❌ Gmail App Password not configured. Please restart the app and enter your password.')
            return redirect(request.url)
            
        if 'file' not in request.files:
            flash('No file selected. Please choose an Excel file.')
            return redirect(request.url)
        file = request.files['file']
        if file.filename == '':
            flash('No file selected. Please choose an Excel file.')
            return redirect(request.url)
        if not file.filename.lower().endswith(('.xlsx', '.xls')):
            flash('Please upload an Excel file (.xlsx or .xls)')
            return redirect(request.url)
        
        try:
            filepath = os.path.join(UPLOAD_FOLDER, file.filename)
            file.save(filepath)
            success_count, total_processed, failed_emails, error_msg = process_excel_and_send_emails(filepath)
            
            if error_msg:
                flash(f'❌ Error: {error_msg}')
            elif success_count > 0:
                success_msg = f'🎉 <strong>SUCCESS!</strong> Sent reminder emails to <strong>{success_count}</strong> out of {total_processed} associates who need to complete their learning.'
                if failed_emails:
                    success_msg += f'<br>⚠️ <strong>Failed to send to:</strong> {", ".join(failed_emails)}'
                flash(success_msg)
            else:
                flash('ℹ️ <strong>No emails needed!</strong> All associates have completed more than 80% of their learning! 🎉')
        except Exception as e:
            flash(f'❌ Error processing file: {str(e)}')
        
        return redirect(url_for('upload_file'))
    
    return render_template_string(HTML_FORM, password_set=bool(GMAIL_PASSWORD))

def process_excel_and_send_emails(filepath):
    try:
        df = pd.read_excel(filepath)
        
        # Validate required columns
        required_columns = ['Email', 'DueDate', 'Percentage']
        missing_columns = [col for col in required_columns if col not in df.columns]
        if missing_columns:
            return 0, 0, [], f"Missing required columns: {', '.join(missing_columns)}"
        
        success_count = 0
        total_processed = 0
        failed_emails = []
        
        print(f"\n📊 Processing {len(df)} rows from Excel file...")
        
        for index, row in df.iterrows():
            try:
                email = str(row.get('Email', '')).strip()
                due_date = row.get('DueDate')
                percentage = float(row.get('Percentage', 0))
                
                if not email or '@' not in email:
                    print(f"❌ Row {index + 1}: Invalid email address: {email}")
                    continue
                
                total_processed += 1
                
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
        
        print(f"\n📈 Summary: {success_count} emails sent, {len(failed_emails)} failed")
        return success_count, total_processed, failed_emails, None
        
    except Exception as e:
        print(f"❌ Error reading Excel file: {str(e)}")
        return 0, 0, [], str(e)

def send_reminder_email(to_email, due_date, percentage):
    # ... existing email code ...
    subject = '🚨 Learning Completion Reminder - Action Required'
    
    # Format due date nicely
    try:
        if isinstance(due_date, str):
            formatted_date = due_date
        else:
            formatted_date = due_date.strftime('%B %d, %Y')
    except:
        formatted_date = str(due_date)
    
    # Create HTML email body
    html_body = f"""
    <html>
    <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
        <div style="max-width: 600px; margin: 0 auto; padding: 20px; border: 1px solid #ddd; border-radius: 10px;">
            <h2 style="color: #d9534f; text-align: center;">🎓 Learning Completion Reminder</h2>
            <p>Dear Associate,</p>
            <p>This is a friendly reminder to complete your assigned learning module.</p>
            <div style="background-color: #f8f9fa; padding: 15px; border-radius: 5px; margin: 20px 0;">
                <h3 style="margin-top: 0; color: #495057;">📊 Current Status:</h3>
                <ul style="list-style-type: none; padding-left: 0;">
                    <li><strong>📈 Completion Progress:</strong> <span style="color: {'#d9534f' if percentage < 50 else '#f0ad4e'}; font-size: 18px; font-weight: bold;">{percentage}%</span></li>
                    <li><strong>📅 Due Date:</strong> <span style="color: #d9534f; font-weight: bold;">{formatted_date}</span></li>
                    <li><strong>🎯 Required Completion:</strong> <strong>80% or higher</strong></li>
                </ul>
            </div>
            <div style="background-color: #fff3cd; padding: 15px; border-radius: 5px; border-left: 4px solid #ffc107;">
                <p><strong>⚠️ Action Required:</strong> Please complete your learning as soon as possible to meet the minimum 80% requirement.</p>
            </div>
            <p style="margin-top: 30px;">If you have any questions or need assistance, please contact the Learning & Development team.</p>
            <p>Best regards,<br><strong>Learning & Development Team</strong></p>
            <hr style="margin-top: 30px; border: none; border-top: 1px solid #eee;">
            <p style="font-size: 12px; color: #6c757d; text-align: center;">This is an automated reminder. Please do not reply to this email.</p>
        </div>
    </body>
    </html>
    """
    
    # Plain text version
    text_body = f"""
    Learning Completion Reminder
    Dear Associate,
    This is a reminder to complete your assigned learning module.
    Current Status:
    - Completion Progress: {percentage}%
    - Due Date: {formatted_date}
    - Required Completion: 80% or higher
    Action Required: Please complete your learning as soon as possible to meet the minimum 80% requirement.
    If you have any questions or need assistance, please contact the Learning & Development team.
    Best regards,
    Learning & Development Team
    """
    
    try:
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
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(GMAIL_EMAIL, GMAIL_PASSWORD)
        
        # Send email
        text = msg.as_string()
        server.sendmail(GMAIL_EMAIL, to_email, text)
        server.quit()
        
        return True
        
    except Exception as e:
        print(f"❌ Failed to send email to {to_email}: {str(e)}")
        return False

def setup_gmail_password():
    global GMAIL_PASSWORD
    print("🔧 Gmail App Password Setup")
    print("=" * 30)
    print(f"Gmail Account: {GMAIL_EMAIL}")
    print()
    print("Please enter your Gmail App Password.")
    print("Format: xxxx xxxx xxxx xxxx (spaces will be removed automatically)")
    print()
    
    while True:
        password = input("App Password: ").strip().replace(' ', '')
        
        if len(password) == 16:
            print(f"\n🔍 Testing password: {password[:4]}{'*' * 12}")
            
            try:
                server = smtplib.SMTP('smtp.gmail.com', 587)
                server.starttls()
                server.login(GMAIL_EMAIL, password)
                server.quit()
                
                print("✅ Password verified successfully!")
                GMAIL_PASSWORD = password
                return True
                
            except Exception as e:
                print(f"❌ Password verification failed: {e}")
                print("Please try again or generate a new App Password.")
                
                retry = input("\nTry again? (y/n): ").lower()
                if retry != 'y':
                    return False
        else:
            print(f"❌ Password should be 16 characters long. You entered {len(password)} characters.")
            
if __name__ == '__main__':
    print("🚀 Learning Completion Reminder System")
    print("=" * 50)
    
    if setup_gmail_password():
        print("\n✅ Gmail configured successfully!")
        print("🌐 Starting web server at: http://localhost:5000")
        print("📧 Ready to send reminder emails!")
        print("=" * 50)
        app.run(debug=True)
    else:
        print("\n❌ Gmail setup cancelled.")
        print("Please restart the app when you have a valid App Password.")
