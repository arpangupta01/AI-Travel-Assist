from pathlib import Path
import traceback
import uvicorn

from fastapi import FastAPI, Request
from fastapi.responses import  JSONResponse

from pydantic import BaseModel

from backend import run_travel_agent

BASE_DIR = Path(__file__).resolve().parent
from City.city import City
from Airport_City_Data.airport import Airports

app = FastAPI(
    title="TripMate AI",
    description="LangGraph Multi-Agent Travel Planner with FastAPI Frontend",
    version="1.0.0"
)


city=City()
text="i want to go from delhi to Goa"
city_data=city.get_city(text)
src=city_data.source
print(src)
dest=city_data.dest
print(dest)
airport=Airports()
src_airport=airport.resolve_airport(src)
print(src_airport)

dest_airport=airport.resolve_airport(dest)
print(dest_airport)




if __name__ == "__main__":
    uvicorn.run(
        "app:app",
        host="127.0.0.1",
        port=8000,
        reload=True
    )