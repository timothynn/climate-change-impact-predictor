"""
Climate Change Impact Predictor - Synthetic Data Generator
Generates synthetic climate and agricultural data for model training
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os

class ClimateDataGenerator:
    def __init__(self, seed=42):
        np.random.seed(seed)
        
    def generate_weather_data(self, n_years=20, n_locations=50):
        """Generate synthetic weather data"""
        
        data = []
        start_date = datetime(2000, 1, 1)
        
        for location_id in range(n_locations):
            # Base climate characteristics for each location
            base_temp = np.random.normal(15, 10)  # Base temperature
            base_rainfall = np.random.exponential(800)  # Base annual rainfall
            temp_trend = np.random.normal(0.03, 0.01)  # Climate change trend
            
            for year in range(n_years):
                current_year = 2000 + year
                
                # Seasonal temperature variation
                for month in range(1, 13):
                    # Temperature with seasonal variation and climate change trend
                    seasonal_factor = np.sin(2 * np.pi * (month - 1) / 12)
                    temp = (base_temp + 10 * seasonal_factor + 
                           temp_trend * year + 
                           np.random.normal(0, 2))
                    
                    # Rainfall with seasonal patterns
                    rainfall_seasonal = 1 + 0.5 * np.sin(2 * np.pi * (month - 6) / 12)
                    rainfall = (base_rainfall / 12 * rainfall_seasonal * 
                              np.random.lognormal(0, 0.3))
                    
                    # Humidity correlated with rainfall and temperature
                    humidity = np.clip(
                        50 + rainfall / 20 - temp * 0.5 + np.random.normal(0, 5),
                        20, 90
                    )
                    
                    # Solar radiation (inversely related to rainfall)
                    solar_radiation = np.clip(
                        200 + 100 * seasonal_factor - rainfall / 10 + np.random.normal(0, 20),
                        50, 350
                    )
                    
                    data.append({
                        'location_id': location_id,
                        'year': current_year,
                        'month': month,
                        'temperature': round(temp, 2),
                        'rainfall': round(rainfall, 2),
                        'humidity': round(humidity, 2),
                        'solar_radiation': round(solar_radiation, 2)
                    })
        
        return pd.DataFrame(data)
    
    def generate_crop_data(self, weather_df):
        """Generate synthetic crop yield data based on weather"""
        
        crop_data = []
        
        # Group weather data by location and year for annual aggregation
        annual_weather = weather_df.groupby(['location_id', 'year']).agg({
            'temperature': 'mean',
            'rainfall': 'sum',
            'humidity': 'mean',
            'solar_radiation': 'mean'
        }).reset_index()
        
        for _, row in annual_weather.iterrows():
            location_id = row['location_id']
            year = row['year']
            
            # Base yield potential for location
            base_yield = np.random.normal(4000, 500)  # kg per hectare
            
            # Weather impact on yield
            # Optimal temperature range: 20-25°C
            temp_factor = 1 - abs(row['temperature'] - 22.5) / 30
            temp_factor = max(0.3, temp_factor)
            
            # Optimal rainfall: 600-1200mm annually
            if 600 <= row['rainfall'] <= 1200:
                rain_factor = 1.0
            elif row['rainfall'] < 600:
                rain_factor = max(0.2, row['rainfall'] / 600)
            else:
                rain_factor = max(0.4, 1 - (row['rainfall'] - 1200) / 2000)
            
            # Humidity impact (optimal 60-70%)
            humidity_factor = 1 - abs(row['humidity'] - 65) / 100
            humidity_factor = max(0.5, humidity_factor)
            
            # Solar radiation impact
            solar_factor = min(1.0, row['solar_radiation'] / 250)
            solar_factor = max(0.4, solar_factor)
            
            # Calculate final yield with some randomness
            yield_multiplier = (temp_factor * rain_factor * 
                              humidity_factor * solar_factor)
            final_yield = (base_yield * yield_multiplier * 
                          np.random.normal(1, 0.1))
            
            # Add climate change impact (declining yields over time)
            climate_impact = 1 - (year - 2000) * 0.005
            final_yield *= climate_impact
            
            crop_data.append({
                'location_id': location_id,
                'year': year,
                'crop_yield': max(100, round(final_yield, 2)),  # Minimum yield
                'temperature_avg': round(row['temperature'], 2),
                'rainfall_total': round(row['rainfall'], 2),
                'humidity_avg': round(row['humidity'], 2),
                'solar_radiation_avg': round(row['solar_radiation'], 2)
            })
        
        return pd.DataFrame(crop_data)
    
    def generate_dataset(self, output_dir='data/raw'):
        """Generate complete synthetic dataset"""
        
        print("🌱 Generating synthetic climate and agricultural data...")
        
        # Create output directory
        os.makedirs(output_dir, exist_ok=True)
        
        # Generate weather data
        print("📊 Generating weather data...")
        weather_df = self.generate_weather_data(n_years=23, n_locations=100)
        weather_file = os.path.join(output_dir, 'weather_data.csv')
        weather_df.to_csv(weather_file, index=False)
        print(f"✅ Weather data saved to {weather_file}")
        
        # Generate crop data
        print("🌾 Generating crop yield data...")
        crop_df = self.generate_crop_data(weather_df)
        crop_file = os.path.join(output_dir, 'crop_data.csv')
        crop_df.to_csv(crop_file, index=False)
        print(f"✅ Crop data saved to {crop_file}")
        
        print(f"\n📈 Dataset Statistics:")
        print(f"Weather records: {len(weather_df):,}")
        print(f"Crop yield records: {len(crop_df):,}")
        print(f"Locations: {weather_df['location_id'].nunique()}")
        print(f"Years: {weather_df['year'].min()}-{weather_df['year'].max()}")
        print(f"Average yield: {crop_df['crop_yield'].mean():.1f} kg/ha")
        
        return weather_df, crop_df

if __name__ == "__main__":
    generator = ClimateDataGenerator()
    generator.generate_dataset()