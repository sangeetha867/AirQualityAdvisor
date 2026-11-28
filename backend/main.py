
from fastapi import FastAPI, HTTPException
import requests

from backend.data_collection import collect_data

app = FastAPI(
    title="Air Quality Health Advisor",
    description="Real-time Air Quality and Weather Data",
    version="1.0"
)

# Home endpoint

@app.get("/")
def home():
    return {
        "message": "Air Quality Health Advisor API is running!"
    }

# Get air quality and weather data

@app.get("/data/{city}")
def get_data(city: str):

    try:
        result = collect_data(city)
        return result

    except ValueError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error)
        )

    except requests.exceptions.RequestException:
        raise HTTPException(
            status_code=503,
            detail="Unable to fetch data from Open-Meteo"
        )
