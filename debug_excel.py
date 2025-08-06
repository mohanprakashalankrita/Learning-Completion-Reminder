import pandas as pd
import os

def debug_excel_file():
    filename = 'New test.xlsx'
    print(f"🔍 DEBUGGING: {filename}")
    print("=" * 50)
    
    # Check if file exists
    if os.path.exists(filename):
        print(f"✅ File exists: {filename}")
    else:
        print(f"❌ File not found: {filename}")
        return
    
    try:
        # Read the Excel file
        df = pd.read_excel(filename)
        print(f"✅ File read successfully")
        print(f"📊 Rows: {len(df)}, Columns: {len(df.columns)}")
        
        print("\n📋 Column Names:")
        for i, col in enumerate(df.columns):
            print(f"  {i+1}. '{col}'")
        
        print("\n📊 Data Preview:")
        print(df.to_string())
        
        print("\n🔍 Analysis:")
        # Check for required columns
        required_columns = ['Email', 'DueDate', 'Percentage']
        missing_columns = [col for col in required_columns if col not in df.columns]
        
        if missing_columns:
            print(f"❌ Missing columns: {missing_columns}")
        else:
            print("✅ All required columns found")
        
        # Check completion percentages
        if 'Percentage' in df.columns:
            print("\n📊 Completion Analysis:")
            for index, row in df.iterrows():
                email = row.get('Email', 'N/A')
                percentage = row.get('Percentage', 'N/A')
                try:
                    pct_float = float(percentage)
                    status = "📧 WILL SEND EMAIL" if pct_float <= 80 else "⏭️ WILL SKIP"
                    print(f"  {index+1}. {email}: {percentage}% - {status}")
                except:
                    print(f"  {index+1}. {email}: {percentage} - ❌ INVALID PERCENTAGE")
            
            # Count emails to send
            low_completion = df[pd.to_numeric(df['Percentage'], errors='coerce') <= 80]
            print(f"\n🎯 Summary: {len(low_completion)} out of {len(df)} associates should receive emails")
        
    except Exception as e:
        print(f"❌ Error reading file: {str(e)}")

if __name__ == "__main__":
    debug_excel_file()
