import pandas as pd
import os

def test_excel_processing():
    """Test the exact logic used by the Flask app"""
    filename = 'New test.xlsx'
    print(f"🔍 Testing app logic with: {filename}")
    print("=" * 50)
    
    try:
        # Read the Excel file (same as app)
        df = pd.read_excel(filename)
        print(f"✅ Excel file read successfully - {len(df)} rows")
        print(f"📋 Columns found: {list(df.columns)}")
        
        # Validate required columns (same as app)
        required_columns = ['Email', 'DueDate', 'Percentage']
        missing_columns = [col for col in required_columns if col not in df.columns]
        if missing_columns:
            print(f"❌ Missing columns: {missing_columns}")
            return
        
        print("✅ All required columns found")
        success_count = 0
        total_processed = 0
        failed_emails = []
        
        print(f"\n📊 Processing {len(df)} rows from Excel file...")
        
        # Process each row (same logic as app)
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
                
                # Check the condition (same as app)
                if percentage <= 80:
                    print(f"📧 SHOULD SEND email to {email} (completion: {percentage}%)")
                    success_count += 1  # Simulate successful send for now
                else:
                    print(f"⏭️ Skipping {email} - completion is {percentage}% (above 80%)")
                    
            except Exception as e:
                print(f"❌ Error processing row {index + 1}: {str(e)}")
                continue
        
        print(f"\n📈 Final Summary:")
        print(f"   - {success_count} emails SHOULD be sent")
        print(f"   - {total_processed} total processed")
        print(f"   - {len(df) - total_processed} rows skipped due to errors")
        
        # Test the final condition used by Flask app
        if success_count > 0:
            print(f"\n✅ App should show: 'SUCCESS! Sent reminder emails to {success_count} associates'")
        else:
            print(f"\n❌ App will show: 'No emails needed! All associates have completed more than 80%'")
    
    except Exception as e:
        print(f"❌ Error reading Excel file: {str(e)}")

if __name__ == "__main__":
    test_excel_processing()
