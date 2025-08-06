import pandas as pd

# Create sample data
data = {
    'Email': [
        'john.doe@company.com',
        'jane.smith@company.com', 
        'mike.johnson@company.com',
        'sarah.wilson@company.com',
        'alex.brown@company.com'
    ],
    'DueDate': [
        '2025-08-15',
        '2025-08-20',
        '2025-08-12', 
        '2025-08-18',
        '2025-08-25'
    ],
    'Percentage': [65, 85, 45, 90, 30]
}

df = pd.DataFrame(data)
df.to_excel('sample_learning_data.xlsx', index=False)
print("Sample Excel file created: sample_learning_data.xlsx")
