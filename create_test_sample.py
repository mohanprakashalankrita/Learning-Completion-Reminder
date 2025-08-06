import pandas as pd

# Create sample data
data = {
    'Email': [
        'john.doe@company.com',
        'jane.smith@company.com', 
        'mike.johnson@company.com',
        'sarah.wilson@company.com',
        'alex.brown@company.com',
        'ajaymalavalli912@gmail.com'
    ],
    'DueDate': [
        '2025-08-15',
        '2025-08-20',
        '2025-08-12', 
        '2025-08-18',
        '2025-08-25',
        '2025-08-10'
    ],
    'Percentage': [65, 85, 45, 90, 30, 10]
}

df = pd.DataFrame(data)
df.to_excel('test_sample.xlsx', index=False)
print("Sample Excel file created: test_sample.xlsx")
print("Associates with ≤80% completion (will receive emails):")
low_completion = df[df['Percentage'] <= 80]
for _, row in low_completion.iterrows():
    print(f"  - {row['Email']}: {row['Percentage']}%")
