import pandas as pd
from sklearn.ensemble import IsolationForest
import numpy as np

# --- 1. SIMULATE THE SENSOR DATA ---
# We are pretending Amazon Athena just handed us this clean data from S3
# Notice how most temperatures are around 2.5, but -10.5 and 15.0 are weird!
data = {
    'sensor_id': ['s1', 's2', 's3', 's4', 's5', 's6', 's7', 's8'],
    'temperature': [2.5, 2.6, 2.4, -10.5, 2.7, 2.5, 15.0, 2.6], 
    'humidity': [65, 64, 66, 20, 65, 64, 99, 65]
}
df = pd.DataFrame(data)

# --- 2. TRAIN THE MACHINE LEARNING MODEL ---
print("Training Machine Learning Model (Anomaly Detection)...")

# 'IsolationForest' is an industry-standard algorithm for finding weird IoT data
# We tell it we expect about 20% of our data to be anomalies (contamination=0.2)
model = IsolationForest(contamination=0.2, random_state=42)

# The robot learns from the temperature and humidity
model.fit(df[['temperature', 'humidity']])

# --- 3. PREDICT ANOMALIES (THE MAGIC) ---
# The model gives a score: 1 means NORMAL, -1 means ANOMALY
df['prediction'] = model.predict(df[['temperature', 'humidity']])
df['status'] = df['prediction'].apply(lambda x: '🚨 ANOMALY ALERT' if x == -1 else '✅ NORMAL')

# --- 4. OUTPUT THE RESULTS ---
print("\n--- GlobeTrack ML Prediction Results ---")
print(df[['sensor_id', 'temperature', 'humidity', 'status']])
print("\nMachine Learning processing complete. Ready to send alerts to CloudWatch!")