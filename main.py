import requests
import os
from datetime import datetime
from dotenv import load_dotenv
from supabase import create_client

# Load environment variables
load_dotenv()

NASA_API_KEY = os.getenv("NASA_API_KEY")
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

# Initialize Supabase client
supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

def fetch_asteroid_data():
    today = datetime.today().strftime('%Y-%m-%d')

    url = f"https://api.nasa.gov/neo/rest/v1/feed?start_date={today}&end_date={today}&api_key={NASA_API_KEY}"

    response = requests.get(url)
    data = response.json()

    asteroids = data["near_earth_objects"][today]

    closest_asteroid = None
    min_distance = float("inf")

    for asteroid in asteroids:

        approach_data = asteroid["close_approach_data"][0]

        distance = float(approach_data["miss_distance"]["kilometers"])

        if distance < min_distance:
            min_distance = distance
            closest_asteroid = {
                "name": asteroid["name"],
                "diameter_meters":
                    asteroid["estimated_diameter"]["meters"]["estimated_diameter_max"],
                "distance_km": distance,
                "velocity_kph":
                    float(approach_data["relative_velocity"]["kilometers_per_hour"]),
                "approach_date": approach_data["close_approach_date"]
            }

    return closest_asteroid


def store_in_supabase(asteroid):

    response = supabase.table("asteroids").insert({
        "name": asteroid["name"],
        "diameter_meters": asteroid["diameter_meters"],
        "distance_km": asteroid["distance_km"],
        "velocity_kph": asteroid["velocity_kph"],
        "approach_date": asteroid["approach_date"]
    }).execute()

    print("Stored in Supabase:", response)


if __name__ == "__main__":

    asteroid = fetch_asteroid_data()

    print("Closest Asteroid Today:")
    print(asteroid)

    store_in_supabase(asteroid)