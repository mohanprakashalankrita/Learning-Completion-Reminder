from flask import Flask, request, render_template_string, redirect, url_for, flash
import pandas as pd
from datetime import datetime
import os

app = Flask(__name__)
app.secret_key = 'supersecretkey'

UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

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
        .email-preview { background: #f8f9fa; border: 1px solid #dee2e6; border-radius: 5px; padding: 15px; margin: 10px 0; }
        .email-header { font-weight: bold; color: #495057; }
    </style>
</head>
<body>
    <div class="container">
        <h1>Learning Completion Reminder System</h1>
        
        <div class="warning">
            <strong>📧 DEMO MODE:</strong><br>
            Email sending is currently in simulation mode. The system will show you what emails would be sent instead of actually sending them.
            This allows you to test the functionality while email setup is being configured.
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
            <input type=submit value="Process File and Preview Emails">
        </form>
        {% with messages = get_flashed_messages() %}
            {% if messages %}
                <div class="messages">
                {% for message in messages %}
                    <div class="{{ 'success' if 'success' in message.lower() or 'would send' in message.lower() else 'error' }}">{{ message|safe }}</div>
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
            success_count, total_processed, email_previews, error_msg = process_excel_and_preview_emails(filepath)
            
            if error_msg:
                flash(f'Error: {error_msg}')
            elif success_count > 0:
                flash(f'✅ <strong>SUCCESS:</strong> Would send reminder emails to <strong>{success_count}</strong> out of {total_processed} associates who need to complete their learning.<br><br>{email_previews}')
            else:
                flash('ℹ️ No reminder emails needed. All associates have completed more than 80% of their learning!')
        except Exception as e:
            flash(f'Error processing file: {str(e)}')
        
        return redirect(url_for('upload_file'))
    return render_template_string(HTML_FORM)

def process_excel_and_preview_emails(filepath):
    try:
        df = pd.read_excel(filepath)
        
        # Validate required columns
        required_columns = ['Email', 'DueDate', 'Percentage']
        missing_columns = [col for col in required_columns if col not in df.columns]
        if missing_columns:
            return 0, 0, "", f"Missing required columns: {', '.join(missing_columns)}"
        
        success_count = 0
        total_processed = 0
        email_previews = ""
        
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
                    success_count += 1
                    email_preview = create_email_preview(email, due_date, percentage)
                    email_previews += email_preview
                    print(f"Would send email to {email} (completion: {percentage}%)")
                else:
                    print(f"Skipping {email} - completion is {percentage}% (above 80%)")
                    
            except Exception as e:
                print(f"Error processing row {index + 1}: {str(e)}")
                continue
        
        return success_count, total_processed, email_previews, None
        
    except Exception as e:
        print(f"Error reading Excel file: {str(e)}")
        return 0, 0, "", str(e)

def create_email_preview(to_email, due_date, percentage):
    # Format due date nicely
    try:
        if isinstance(due_date, str):
            formatted_date = due_date
        else:
            formatted_date = due_date.strftime('%B %d, %Y')
    except:
        formatted_date = str(due_date)
    
    color = '#d9534f' if percentage < 50 else '#f0ad4e'
    
    preview = f'''
    <div class="email-preview">
        <div class="email-header">📧 Email to: {to_email}</div>
        <div><strong>Subject:</strong> 🚨 Learning Completion Reminder - Action Required</div>
        <div><strong>Completion:</strong> <span style="color: {color}; font-weight: bold;">{percentage}%</span></div>
        <div><strong>Due Date:</strong> {formatted_date}</div>
        <div><strong>Status:</strong> ⚠️ Needs to complete learning (below 80% threshold)</div>
    </div>
    '''
    return preview

if __name__ == '__main__':
    print("🚀 Starting Learning Completion Reminder System (DEMO MODE)...")
    print("📧 Email sending is in simulation mode")
    print("🌐 Open your browser and go to: http://localhost:5000")
    print("📝 Upload test_sample.xlsx to see what emails would be sent")
    print("-" * 50)
    app.run(debug=True)
