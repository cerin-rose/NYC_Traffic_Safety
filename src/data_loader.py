import pandas as pd
import requests
import os

def fetch_nyc_collision_data(limit=100000, output_path='data/raw/nyc_collisions.parquet'):
    """
    Fetches NYC Motor Vehicle Collision data from Socrata API.
    API: https://data.cityofnewyork.us/resource/h9gi-nx95.csv
    """
    print(f"Fetching {limit} records from NYC Open Data...")
    
    # Using the CSV endpoint with params for automatic encoding
    url = "https://data.cityofnewyork.us/resource/h9gi-nx95.csv"
    params = {
        "$limit": limit,
        "$order": "crash_date DESC"
    }
    
    try:
        response = requests.get(url, params=params)
        response.raise_for_status()
        
        from io import StringIO
        df = pd.read_csv(StringIO(response.text))
        
        # Create directory if it doesn't exist
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        # Save as parquet for efficiency
        df.to_parquet(output_path, index=False)
        print(f"Successfully saved {len(df)} records to {output_path}")
        return df
    except Exception as e:
        print(f"Error fetching data: {e}")
        return None

if __name__ == "__main__":
    # Fetch a substantial chunk for the analysis
    # Adjust limit as needed for your local machine performance
    fetch_nyc_collision_data(limit=200000)
