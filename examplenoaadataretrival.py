import requests
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

class NOAAWeatherAPI:
    def __init__(self, api_token=None):
        self.base_url = "https://www.ncei.noaa.gov/access/services/data/v1"
        self.api_token = api_token
    
    def get_daily_summaries(self, station_ids, start_date, end_date, data_types=None):
        """
        Get daily weather summaries
        """
        if data_types is None:
            # Default PCA-relevant weather variables
            data_types = [
                'TMAX', 'TMIN', 'TAVG',  # Temperature
                'PRCP', 'SNWD', 'SNOW',  # Precipitation/Snow
                'AWND', 'WSF2', 'WSF5',  # Wind
                'DP01', 'DP05', 'DP10',  # Dew point
                'PSUN', 'TSUN',          # Sun
                'WDF2', 'WDF5',          # Wind direction
                'WT01', 'WT02', 'WT03'   # Weather types
            ]
        
        params = {
            'dataset': 'daily-summaries',
            'stations': ','.join(station_ids),
            'startDate': start_date,
            'endDate': end_date,
            'dataTypes': ','.join(data_types),
            'format': 'json',
            'units': 'metric',
            'includeStationName': 'true',
            'includeStationLocation': 'true'
        }
        
        if self.api_token:
            params['token'] = self.api_token
        
        try:
            response = requests.get(self.base_url, params=params, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            if not data:
                print("Warning: No data returned from API")
                return pd.DataFrame()
                
            return pd.DataFrame(data)
            
        except requests.exceptions.RequestException as e:
            print(f"API Request Error: {e}")
            return None
        except Exception as e:
            print(f"Data Processing Error: {e}")
            return None

# Example usage
def collect_pca_ready_data():
    """
    Collect weather data specifically for PCA analysis
    """
    api_token = "token ahah" 
    noaa = NOAAWeatherAPI(api_token=api_token)
    
    # Example station IDs
    stations = [
        'USW00094728',  # NY Central Park
        'USW00013743',  # Chicago
        'USW00023174',  # Los Angeles
        'USW00012918'   # Houston
    ]
    
    # 10 years of data for PCA (2014-2024)
    end_date = datetime(2024, 1, 1).strftime('%Y-%m-%d')
    start_date = datetime(2014, 1, 1).strftime('%Y-%m-%d')

    
    print(f"Collecting data from {start_date} to {end_date}")
    
    weather_data = noaa.get_daily_summaries(
        station_ids=stations,
        start_date=start_date,
        end_date=end_date
    )
    
    return weather_data

def preprocess_weather_data(df):
    """
    Preprocess weather data for PCA and predictive modeling
    """
    if df is None or df.empty:
        return None
    
    # Convert date column to datetime
    if 'DATE' in df.columns:
        df['DATE'] = pd.to_datetime(df['DATE'])
        df = df.sort_values('DATE')
    
    # Handle missing values - forward fill then backward fill
    numeric_columns = df.select_dtypes(include=[np.number]).columns
    df[numeric_columns] = df[numeric_columns].fillna(method='ffill').fillna(method='bfill')
    
    # Remove rows with too many missing values (>50% missing)
    threshold = len(df.columns) * 0.5
    df = df.dropna(thresh=threshold)
    
    print(f"After preprocessing: {len(df)} records")
    print(f"Date range: {df['DATE'].min()} to {df['DATE'].max()}")
    print(f"Numeric columns: {len(numeric_columns)}")
    
    return df

# Get and preprocess the data
print("Fetching weather data...")
raw_data = collect_pca_ready_data()

if raw_data is not None:
    print(f"Successfully collected {len(raw_data)} records")
    print("Available columns:", raw_data.columns.tolist())
    
    # Preprocess the data
    processed_data = preprocess_weather_data(raw_data)
    
    if processed_data is not None:
        # Save the data for use in both PCA and predictive modeling
        processed_data.to_csv('weather_data_10years.csv', index=False)
        print("Data saved to 'weather_data_10years.csv'")
    else:
        print("Data preprocessing failed")
else:
    print("Failed to collect weather data")