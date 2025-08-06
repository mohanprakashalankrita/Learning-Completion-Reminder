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

# Working Gmail credentials
GMAIL_EMAIL = 'mohanprakashalankrita@gmail.com'
GMAIL_PASSWORD = 'pxat iudt aadn syrh'  # App Password with spaces exactly as provided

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
        .success { color: green; background: #d4edda; padding: 10px; border-radius: 5px; }
        .error { color: red; background: #f8d7da; padding: 10px; border-radius: 5px; }
        .info { background: #d1ecf1; padding: 15px; border-radius: 5px; margin: 20px 0; }
        .working { background: #d4edda; padding: 15px; border-radius: 5px; margin: 20px 0; color: #155724; }
    </style>
</head>
<body>
    <div class="container">
        <h1>🎓 Learning Completion Reminder System</h1>
        
        <div class="working">
            <strong>✅ FULLY FUNCTIONAL:</strong><br>
            📧 <strong>Gmail:</strong> mohanprakashalankrita@gmail.com<br>
            🔐 <strong>Authentication:</strong> Working App Password<br>
            📊 <strong>Logic:</strong> Sends emails to associates with <100% completion<br>
            🚀 <strong>Status:</strong> Ready to send real emails!
        </div>
        
        <div class="info">
            <strong>📋 Instructions:</strong>
            <ul>
                <li>Upload an Excel file with columns: <strong>Associate ID</strong>, <strong>Associate Name</strong>, <strong>Course Name</strong>, <strong>Email</strong>, <strong>DueDate</strong>, <strong>Percentage</strong></li>
                <li>Only associates with completion below 100% will receive reminder emails</li>
                <li>Associates with 100% completion will be skipped automatically</li>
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
                    <div class="{{ 'success' if 'sent' in message.lower() or 'success' in message.lower() else 'error' }}">{{ message }}</div>
                {% endfor %}
                </div>
            {% endif %}
        {% endwith %}
        
        <footer style="text-align: center; margin-top: 50px; padding-top: 20px; border-top: 1px solid #ddd; color: #666; font-size: 14px;">
            <p><strong>Designed by Alankrita Mohan Prakash</strong></p>
            <p>06-08-2025</p>
        </footer>
    </div>
</body>
</html>
'''

@app.route('/', methods=['GET', 'POST'])
def upload_file():
    if request.method == 'POST':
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
                flash('ℹ️ <strong>No emails needed!</strong> All associates have 100% completion! 🎉')
        except Exception as e:
            flash(f'❌ Error processing file: {str(e)}')
        
        return redirect(url_for('upload_file'))
    return render_template_string(HTML_FORM)

def process_excel_and_send_emails(filepath):
    try:
        print(f"\n📂 Processing file: {filepath}")
        df = pd.read_excel(filepath)
        print(f"✅ Excel file read successfully - {len(df)} rows")
        print(f"📋 Columns found: {list(df.columns)}")
        
        # Validate required columns
        required_columns = ['Associate ID', 'Associate Name', 'Course Name', 'Email', 'DueDate', 'Percentage']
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
                associate_id = str(row.get('Associate ID', '')).strip()
                associate_name = str(row.get('Associate Name', '')).strip()
                course_name = str(row.get('Course Name', '')).strip()
                email = str(row.get('Email', '')).strip()
                due_date = row.get('DueDate')
                percentage = float(row.get('Percentage', 0))
                
                print(f"\n🔍 Row {index + 1}: {associate_name} ({associate_id}), Course: {course_name}, Email: {email}, Due: {due_date}, Progress: {percentage}%")
                
                if not email or '@' not in email:
                    print(f"❌ Row {index + 1}: Invalid email address: {email}")
                    continue
                
                if not associate_id or not associate_name or not course_name:
                    print(f"❌ Row {index + 1}: Missing required information (ID: {associate_id}, Name: {associate_name}, Course: {course_name})")
                    continue
                
                total_processed += 1
                print(f"✅ Valid record: {associate_name} - {email}")
                
                # Only send reminder if completion is below 100%
                if percentage < 100:
                    print(f"📧 Sending email to {associate_name} at {email} (completion: {percentage}%)")
                    if send_reminder_email(email, due_date, percentage, associate_name, course_name, associate_id):
                        success_count += 1
                        print(f"✅ Email sent successfully to {associate_name}")
                    else:
                        failed_emails.append(f"{associate_name} ({email})")
                        print(f"❌ Failed to send email to {associate_name}")
                else:
                    print(f"⏭️ Skipping {associate_name} - completion is {percentage}% (100% completed)")
                    
            except Exception as e:
                print(f"❌ Error processing row {index + 1}: {str(e)}")
                continue
        
        print(f"\n📈 Final Summary: {success_count} emails sent, {len(failed_emails)} failed, {total_processed} total processed")
        return success_count, total_processed, failed_emails, None
        
    except Exception as e:
        print(f"❌ Error reading Excel file: {str(e)}")
        return 0, 0, [], str(e)

def send_reminder_email(to_email, due_date, percentage, associate_name, course_name, associate_id):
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
            
            <p>Dear {associate_name},</p>
            
            <p>This is a friendly reminder to complete your assigned learning module.</p>
            
            <div style="background-color: #f8f9fa; padding: 15px; border-radius: 5px; margin: 20px 0;">
                <h3 style="margin-top: 0; color: #495057;">👤 Associate Details:</h3>
                <ul style="list-style-type: none; padding-left: 0;">
                    <li><strong>🆔 Associate ID:</strong> {associate_id}</li>
                    <li><strong>👨‍� Name:</strong> {associate_name}</li>
                    <li><strong>📚 Course:</strong> {course_name}</li>
                </ul>
            </div>
            
            <div style="background-color: #f8f9fa; padding: 15px; border-radius: 5px; margin: 20px 0;">
                <h3 style="margin-top: 0; color: #495057;">�📊 Current Status:</h3>
                <ul style="list-style-type: none; padding-left: 0;">
                    <li><strong>📈 Completion Progress:</strong> <span style="color: {'#d9534f' if percentage < 50 else '#f0ad4e'}; font-size: 18px; font-weight: bold;">{percentage}%</span></li>
                    <li><strong>📅 Due Date:</strong> <span style="color: #d9534f; font-weight: bold;">{formatted_date}</span></li>
                    <li><strong>🎯 Required Completion:</strong> <strong>100%</strong></li>
                </ul>
            </div>
            
            <div style="background-color: #fff3cd; padding: 15px; border-radius: 5px; border-left: 4px solid #ffc107;">
                <p><strong>⚠️ Action Required:</strong> Please complete your learning as soon as possible to reach 100% completion.</p>
            </div>
            
            <div style="text-align: center; margin: 30px 0;">
                <p style="font-size: 18px; color: #007bff;"><strong>🚀 Complete your learning today!</strong></p>
            </div>
            
            <p style="margin-top: 30px;">If you have any questions or need assistance, please contact the Learning & Development team.</p>
            
            <p>Best regards,<br>
            <strong>Learning & Development Team</strong></p>
            
            <hr style="margin-top: 30px; border: none; border-top: 1px solid #eee;">
            <p style="font-size: 12px; color: #6c757d; text-align: center;">
                This is an automated reminder. Please do not reply to this email.
            </p>
        </div>
    </body>
    </html>
    """
    
    # Plain text version
    text_body = f"""
    Learning Completion Reminder
    
    Dear {associate_name},
    
    This is a reminder to complete your assigned learning module.
    
    Associate Details:
    - Associate ID: {associate_id}
    - Name: {associate_name}
    - Course: {course_name}
    
    Current Status:
    - Completion Progress: {percentage}%
    - Due Date: {formatted_date}
    - Required Completion: 100%
    
    Action Required: Please complete your learning as soon as possible to reach 100% completion.
    
    If you have any questions or need assistance, please contact the Learning & Development team.
    
    Best regards,
    Learning & Development Team
    
    ---
    This is an automated reminder. Please do not reply to this email.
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

if __name__ == '__main__':
    print("🚀 Starting Learning Completion Reminder System...")
    print("=" * 50)
    print(f"📧 Gmail: {GMAIL_EMAIL}")
    print("🔐 Authentication: ✅ Working App Password")
    print("📊 Logic: Send emails to associates with <100% completion")
    print("🌐 Web Interface: http://localhost:5000")
    print("=" * 50)
    print("💡 Ready to send REAL emails! Upload your Excel file.")
    print()
    app.run(debug=True)
