import random
from datetime import datetime


def search_flights(origin: str, destination: str, start_date: str, end_date: str):
    airlines = ["SAS", "Norwegian", "Lufthansa", "KLM", "Ryanair", "Air France"]
    departure_times = ["06:45", "09:30", "12:15", "15:40", "18:20", "21:05"]
    arrival_times = ["09:55", "12:50", "15:35", "19:10", "22:05", "23:55"]

    results = []

    for i in range(8):
        price = random.randint(120, 700)
        duration = random.choice(["2h 10m", "3h 25m", "5h 40m", "7h 15m"])
        stops = random.choice([0, 1, 1, 2])
        departure_time = random.choice(departure_times)
        arrival_time = random.choice(arrival_times)

        results.append({
            "id": f"flight_{i + 1}",
            "airline": random.choice(airlines),
            "origin": origin,
            "destination": destination,
            "start_date": start_date,
            "end_date": end_date,
            "departure_time": departure_time,
            "arrival_time": arrival_time,
            "price": price,
            "duration": duration,
            "stops": stops,
        })

    return results


def search_accommodations(destination: str, start_date: str, end_date: str):
    hotel_names = [
        "Central Comfort Hotel",
        "Budget City Stay",
        "Urban Boutique Rooms",
        "Grand Riverside Hotel",
        "Cozy Apartment Suite",
        "Modern Traveler Hostel",
        "Old Town Residence",
        "Skyline Business Hotel",
    ]

    results = []

    for i in range(8):
        nightly_price = random.randint(45, 230)
        rating = round(random.uniform(3.5, 4.9), 1)

        results.append({
            "id": f"hotel_{i + 1}",
            "name": hotel_names[i],
            "destination": destination,
            "nightly_price": nightly_price,
            "rating": rating,
            "location": random.choice([
                "City center",
                "Near airport",
                "Old town",
                "Beach area",
                "Business district",
            ]),
            "amenities": random.sample(
                ["WiFi", "Breakfast", "Gym", "Pool", "Parking", "Kitchen", "Pet friendly"],
                k=3,
            ),
        })

    return results


def estimate_trip_days(start_date: str, end_date: str) -> int:
    start = datetime.fromisoformat(start_date)
    end = datetime.fromisoformat(end_date)
    return max((end - start).days, 1)
