import pandas as pd
import numpy as np

def clean_collision_data(input_path, output_path):
    """
    Cleans and prepares NYC collision data for analysis.
    """
    print(f"Loading raw data from {input_path}...")
    df = pd.read_parquet(input_path)
    
    initial_shape = df.shape
    
    # 1. Combine Date and Time
    df['crash_timestamp'] = pd.to_datetime(df['crash_date'].astype(str) + ' ' + df['crash_time'].astype(str))
    
    # 2. Filter out records with missing coordinates (essential for geospatial analysis)
    # Ethical note: We acknowledge that collisions without coordinates might represent 
    # specific reporting patterns, but for spatial modeling, valid geometry is required.
    df = df.dropna(subset=['latitude', 'longitude'])
    
    # 3. Fill missing borough info based on coordinates (simplified - forward fill for demo)
    # In a full project, we'd use a spatial join with NYC borough boundaries.
    df['borough'] = df['borough'].fillna('UNKNOWN')
    
    # 4. Normalize injuries and fatalities to numeric
    numeric_cols = [
        'number_of_persons_injured', 'number_of_persons_killed',
        'number_of_pedestrians_injured', 'number_of_pedestrians_killed',
        'number_of_cyclist_injured', 'number_of_cyclist_killed',
        'number_of_motorist_injured', 'number_of_motorist_killed'
    ]
    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)

    # 5. Severity Scoring (Domain Expert Layer)
    # Metric: Weighted Impact Score (WIS)
    # Fatality = 10 units, Injury = 1 unit
    df['severity_score'] = (df['number_of_persons_killed'] * 10) + (df['number_of_persons_injured'] * 1)
    
    # 6. Feature Engineering: Time Components
    df['hour'] = df['crash_timestamp'].dt.hour
    df['day_of_week'] = df['crash_timestamp'].dt.day_name()
    df['month'] = df['crash_timestamp'].dt.month
    df['year'] = df['crash_timestamp'].dt.year
    
    # 7. Categorize High-Risk Zones (Night-time vs Rush Hour)
    def categorize_time(hour):
        if 7 <= hour <= 10: return 'Morning Rush'
        if 16 <= hour <= 19: return 'Evening Rush'
        if 23 <= hour or hour <= 4: return 'Late Night (High Fatigue)'
        return 'Off-Peak'
    
    df['time_category'] = df['hour'].apply(categorize_time)

    final_shape = df.shape
    print(f"Cleaning complete. Reduced from {initial_shape[0]} to {final_shape[0]} records.")
    
    df.to_parquet(output_path, index=False)
    print(f"Processed data saved to {output_path}")
    return df

if __name__ == "__main__":
    clean_collision_data(
        'data/raw/nyc_collisions.parquet', 
        'data/processed/collisions_cleaned.parquet'
    )
