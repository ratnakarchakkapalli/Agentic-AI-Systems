import pandas as pd
import numpy as np
from datetime import datetime, timedelta

# Set random seed for reproducibility
np.random.seed(42)

# Generate sample sales data
n_records = 500

# Date range for the past year
start_date = datetime.now() - timedelta(days=365)
dates = [start_date + timedelta(days=i) for i in range(365)]

# Create sample sales data
data = {
    'date': np.random.choice(dates, n_records),
    'product_id': np.random.randint(1001, 1020, n_records),
    'product_name': np.random.choice([
        'Laptop Pro', 'Smartphone X', 'Tablet Ultra', 'Headphones Premium',
        'Monitor 4K', 'Keyboard Wireless', 'Mouse Gaming', 'Camera Digital',
        'Speaker Bluetooth', 'Watch Smart', 'Charger Fast', 'Case Protective',
        'Stand Laptop', 'Hub USB', 'Drive External', 'Cable HDMI',
        'Adapter Power', 'Light LED', 'Microphone USB'
    ], n_records),
    'category': np.random.choice([
        'Electronics', 'Computers', 'Accessories', 'Audio', 'Photography'
    ], n_records),
    'quantity_sold': np.random.randint(1, 20, n_records),
    'unit_price': np.round(np.random.uniform(19.99, 999.99, n_records), 2),
    'customer_id': np.random.randint(2001, 2500, n_records),
    'sales_rep': np.random.choice([
        'Alice Johnson', 'Bob Smith', 'Carol Davis', 'David Wilson',
        'Emily Brown', 'Frank Miller', 'Grace Lee', 'Henry Taylor'
    ], n_records),
    'region': np.random.choice(['North', 'South', 'East', 'West'], n_records),
    'discount_percent': np.random.choice([0, 5, 10, 15, 20], n_records),
}

# Calculate derived fields
df = pd.DataFrame(data)
df['total_sales'] = df['quantity_sold'] * df['unit_price']
df['discount_amount'] = df['total_sales'] * (df['discount_percent'] / 100)
df['net_sales'] = df['total_sales'] - df['discount_amount']

# Add some missing values to make it more realistic
missing_indices = np.random.choice(df.index, size=int(0.05 * len(df)), replace=False)
df.loc[missing_indices[:10], 'sales_rep'] = np.nan
df.loc[missing_indices[10:20], 'discount_percent'] = np.nan

# Sort by date
df = df.sort_values('date').reset_index(drop=True)

# Save to CSV
df.to_csv('data/sample_sales_data.csv', index=False)

print(f"Sample sales data created with {len(df)} records")
print(f"Columns: {list(df.columns)}")
print(f"Date range: {df['date'].min()} to {df['date'].max()}")
print(f"Total sales value: ${df['net_sales'].sum():,.2f}")
print(f"Missing values: {df.isnull().sum().sum()}")
print("Sample sales data saved to: data/sample_sales_data.csv")
