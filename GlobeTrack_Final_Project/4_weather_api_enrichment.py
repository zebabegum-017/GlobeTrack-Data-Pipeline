import random
import pandas as pd

# --- 1. THE EXTERNAL API (The Weather Website) ---
def fetch_weather_data(city):
    """Pretends to call a weather website to get the local temperature."""
    print(f"Calling External Weather API for: {city}...")
    
    # We randomly generate some weather just to prove the concept works!
    weather_conditions = ['Sunny', 'Heavy Rain', 'Snowstorm', 'Cloudy']
    return {
        'outside_temp_c': round(random.uniform(-10.0, 35.0), 1),
        'weather': random.choice(weather_conditions)
    }

# --- 2. OUR TRUCK DATA (From the Database) ---
# Imagine this is the data our truck just sent us
truck_data = pd.DataFrame({
    'sensor_id': ['s1', 's2', 's3'],
    'cargo_temp': [2.5, 2.6, 2.4],
    'city': ['New York', 'Chicago', 'Miami']
})

print("--- Original Truck Data ---")
print(truck_data)
print("\n")

# --- 3. THE ENRICHMENT PROCESS (Mixing them together) ---
print("Enriching data with External API...\n")

outside_temps = []
conditions = []

# Loop through each truck, ask the API for the weather in that city
for location in truck_data['city']:
    api_response = fetch_weather_data(location)
    outside_temps.append(api_response['outside_temp_c'])
    conditions.append(api_response['weather'])

# Add the new weather columns to our truck data
truck_data['outside_temp'] = outside_temps
truck_data['outside_weather'] = conditions

# --- 4. THE FINAL ENRICHED DATA ---
print("\n--- Final Enriched Data (Ready for AWS S3) ---")
print(truck_data)
print("\nSuccess! External data has been merged with our internal truck logs.")