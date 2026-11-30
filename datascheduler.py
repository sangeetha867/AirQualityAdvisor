import time
from datetime import datetime
from backend.data_collection import collect_data

CITY = "Bengaluru"

while True:
    try:
        print(f"\nCollecting data at {datetime.now()}")

        data = collect_data(CITY)

        print("Air quality and weather data saved successfully!")

    except Exception as error:
        print("Error collecting data:", error)

    print("Next collection after 1 hour.")

    time.sleep(3600)
