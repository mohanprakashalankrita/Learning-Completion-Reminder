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

# Email configuration - you can easily switch providers here
EMAIL_CONFIG = {
    'gmail': {
        'smtp_server': 'smtp.gmail.com',
        'smtp_port': 587,
        'email': 'ajaymalleshforhithub@gmail.com',
        'password': 'oaatxlobebfapgch',  # App Password
        'use_tls': True
    },
    'outlook': {
        'smtp_server': 'smtp-mail.outlook.com',
        'smtp_port': 587,
        'email': 'ajaytestforappremainder@outlook.com',
        'password': 'test@outlook',
        'use_tls': True
    },
    'yahoo': {
        'smtp_server': 'smtp.mail.yahoo.com',
        'smtp_port': 587,
        'email': 'your-yahoo@yahoo.com',  # Change this if needed
        'password': 'your-app-password',
        'use_tls': True
    }
}

# Current email provider - change this to switch providers
CURRENT_PROVIDER = 'outlook'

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
        .warning { background: #fff3cd; padding: 15px; border-radius: 5px; margin: 20px 0; color: #856404; }
    </style>
</head>
<body>
    <div class="container">
        <h1>Learning Completion Reminder System</h1>
        
        <div class="info">
            <strong>✅ Email Provider:</strong> Outlook (ajaytestforappremainder@outlook.com)<br>
            <strong>🔧 Authentication:</strong> Standard password configured<br>
            <strong>📊 Threshold:</strong> Sends emails to associates with ≤80% completion
        </div>
        
        <div class="info">
            <strong>Instructions:</strong>
            <ul>
                <li>Upload an Excel file with columns: <strong>Email</strong>, <strong>DueDate</strong>, <strong>Percentage</strong></li>
                <li>Only associates with completion ≤ 80% will receive reminder emails</li>
                <li>Date format: YYYY-MM-DD (e.g., 2025-08-15)</li>
                <li>Use the file: <strong>test_sample.xlsx</strong> for testing</li>
            </ul>
        </div>
        <form method=post enctype=multipart/form-data class="upload-form">
            <input type=file name=file accept=".xlsx,.xls" required>
            <br><br>
            <input type=submit value="Upload and Send Reminders">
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
                flash(f'Error: {error_msg}')
            elif success_count > 0:
                flash(f'✅ Successfully sent reminder emails to {success_count} out of {total_processed} associates who need to complete their learning.')
                if failed_emails:
                    flash(f'⚠️ Failed to send emails to: {", ".join(failed_emails)}')
            else:
                flash('ℹ️ No reminder emails sent. All associates have completed more than 80% of their learning!')
        except Exception as e:
            flash(f'Error processing file: {str(e)}')
        
        return redirect(url_for('upload_file'))
    return render_template_string(HTML_FORM)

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
        
        for index, row in df.iterrows():
            try:
                email = str(row.get('Email', '')).strip()
                due_date = row.get('DueDate')
                percentage = float(row.get('Percentage', 0))
                
                if not email or '@' not in email:
                    print(f"Row {index + 1}: Invalid email address: {email}")
                    continue
                
                total_processed += 1
                
                # Only send reminder if completion is 80% or less
                if percentage <= 80:
                    print(f"Attempting to send email to {email} (completion: {percentage}%)")
                    if send_reminder_email(email, due_date, percentage):
                        success_count += 1
                        print(f"✅ Email sent successfully to {email}")
                    else:
                        failed_emails.append(email)
                        print(f"❌ Failed to send email to {email}")
                else:
                    print(f"Skipping {email} - completion is {percentage}% (above 80%)")
                    
            except Exception as e:
                print(f"Error processing row {index + 1}: {str(e)}")
                continue
        
        return success_count, total_processed, failed_emails, None
        
    except Exception as e:
        print(f"Error reading Excel file: {str(e)}")
        return 0, 0, [], str(e)

def send_reminder_email(to_email, due_date, percentage):
    config = EMAIL_CONFIG[CURRENT_PROVIDER]
    from_email = config['email']
    password = config['password']
    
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
            <h2 style="color: #d9534f; text-align: center;">Learning Completion Reminder</h2>
            
            <p>Dear Associate,</p>
            
            <p>This is a friendly reminder to complete your assigned learning module.</p>
            
            <div style="background-color: #f8f9fa; padding: 15px; border-radius: 5px; margin: 20px 0;">
                <h3 style="margin-top: 0; color: #495057;">Current Status:</h3>
                <ul style="list-style-type: none; padding-left: 0;">
                    <li><strong>📊 Completion Progress:</strong> <span style="color: {'#d9534f' if percentage < 50 else '#f0ad4e'}; font-size: 18px;">{percentage}%</span></li>
                    <li><strong>📅 Due Date:</strong> <span style="color: #d9534f;">{formatted_date}</span></li>
                    <li><strong>🎯 Required Completion:</strong> 80% or higher</li>
                </ul>
            </div>
            
            <div style="background-color: #fff3cd; padding: 15px; border-radius: 5px; border-left: 4px solid #ffc107;">
                <p><strong>⚠️ Action Required:</strong> Please complete your learning as soon as possible to meet the minimum 80% requirement.</p>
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
        msg['From'] = from_email
        msg['To'] = to_email
        msg['Subject'] = subject
        
        # Add both plain text and HTML versions
        part1 = MIMEText(text_body, 'plain')
        part2 = MIMEText(html_body, 'html')
        
        msg.attach(part1)
        msg.attach(part2)
        
        # Connect to SMTP server
        server = smtplib.SMTP(config['smtp_server'], config['smtp_port'])
        if config['use_tls']:
            server.starttls()
        server.login(from_email, password)
        
        # Send email
        text = msg.as_string()
        server.sendmail(from_email, to_email, text)
        server.quit()
        
        return True
        
    except smtplib.SMTPAuthenticationError as e:
        print(f"❌ Email authentication failed for {to_email}: {str(e)}")
        print(f"💡 Provider: {CURRENT_PROVIDER} - {config['email']}")
        return False
    except Exception as e:
        print(f"❌ Failed to send email to {to_email}: {str(e)}")
        return False

if __name__ == '__main__':
    print("🚀 Starting Learning Completion Reminder System...")
    print(f"📧 Email Provider: {CURRENT_PROVIDER.upper()}")
    print(f"📨 From: {EMAIL_CONFIG[CURRENT_PROVIDER]['email']}")
    print("🌐 Open your browser and go to: http://localhost:5000")
    print("📝 Upload test_sample.xlsx to test the system")
    print("-" * 50)
    app.run(debug=True)
