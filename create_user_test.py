import pandas as pd

# Create your test data
data = {
    'Email': [
        'ajaymalavalli912@gmail.com',
        'ajaynew96326@gmail.com', 
        'ajaymfirst@gmail.com'
    ],
    'DueDate': [
        '8/4/2025',
        '8/4/2025',
        '8/4/2025'
    ],
    'Percentage': [10, 89, 50]
}

df = pd.DataFrame(data)
df.to_excel('user_test_data.xlsx', index=False)
print("✅ Created user_test_data.xlsx with your data")
print("\n📊 Data Analysis:")
print("Associates who will receive emails (≤80% completion):")
for _, row in df.iterrows():
    if row['Percentage'] <= 80:
        print(f"  📧 {row['Email']}: {row['Percentage']}% - WILL RECEIVE EMAIL")
    else:
        print(f"  ✅ {row['Email']}: {row['Percentage']}% - WILL BE SKIPPED")

print(f"\n🎯 Summary: {len(df[df['Percentage'] <= 80])} out of {len(df)} associates will receive reminder emails")
