import pandas as pd
import numpy as np

# Create sample dataset for demonstration
np.random.seed(42)

# Generate sample sales data
data = {
    'product_id': range(1, 1001),
    'revenue': np.random.normal(50000, 15000, 1000),
    'units_sold': np.random.randint(100, 1000, 1000),
    'region': np.random.choice(['North', 'South', 'East', 'West'], 1000),
    'product_category': np.random.choice(['Electronics', 'Clothing', 'Books', 'Home'], 1000),
    'quarter': np.random.choice(['Q1', 'Q2', 'Q3', 'Q4'], 1000),
    'marketing_spend': np.random.normal(5000, 2000, 1000),
    'customer_rating': np.random.uniform(1, 5, 1000),
    'return_rate': np.random.uniform(0, 0.15, 1000)
}

df = pd.DataFrame(data)

# Clean the data to ensure realistic values
df['revenue'] = df['revenue'].clip(lower=10000)
df['marketing_spend'] = df['marketing_spend'].clip(lower=1000)

# Introduce some missing values for testing
missing_indices = np.random.choice(df.index, size=50, replace=False)
df.loc[missing_indices, 'customer_rating'] = np.nan

# Add some outliers
outlier_indices = np.random.choice(df.index, size=10, replace=False)
df.loc[outlier_indices, 'revenue'] = df.loc[outlier_indices, 'revenue'] * 5

# Save the dataset
df.to_csv('data/sample_dataset.csv', index=False)
print(f"Sample dataset created with {len(df)} rows and {len(df.columns)} columns")
print(f"Missing values: {df.isnull().sum().sum()}")
print(f"Dataset saved to: data/sample_dataset.csv")
