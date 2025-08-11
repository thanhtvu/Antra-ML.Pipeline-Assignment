
# scripts/generate_data.py
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

# Number of data points
num_records = 1000

# Start time
end_time = datetime.now()
start_time = end_time - timedelta(days=1)

# Generate timestamps
timestamps = pd.to_datetime(np.linspace(start_time.timestamp(), end_time.timestamp(), num_records), unit='s')

# Generate temperature and humidity data with some noise
base_temp = 20 + 5 * np.sin(np.linspace(0, 4 * np.pi, num_records))
temperature = base_temp + np.random.normal(0, 0.5, num_records)

base_humidity = 50 + 10 * np.cos(np.linspace(0, 4 * np.pi, num_records))
humidity = base_humidity + np.random.normal(0, 2, num_records)
humidity = np.clip(humidity, 0, 100) # Humidity is between 0 and 100

# Create DataFrame
df = pd.DataFrame({
    'timestamp': timestamps,
    'temperature': temperature,
    'humidity': humidity
})

# Introduce some missing values for the cleaning job
for col in ['temperature', 'humidity']:
    df.loc[df.sample(frac=0.05).index, col] = np.nan

# Save to CSV in the data directory
output_path = '../data/raw_sensor_data.csv'
df.to_csv(output_path, index=False, date_format='%Y-%m-%dT%H:%M:%SZ')

print(f"Sample data generated and saved to {output_path}")