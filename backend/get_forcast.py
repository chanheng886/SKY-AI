import requests
import json

def get_forcast(city):
  response = requests.get(
    "https://geocoding-api.open-meteo.com/v1/search",
    params={
      "name" : city,
      "count" : 1
    }
  )
  response.raise_for_status()
  geo = response.json()

  if "results" not in geo:
    return {"Error: " : "City name not found!"}
  place = geo["results"][0]

  response = requests.get(
    "https://api.open-meteo.com/v1/forecast",
    params={
      "latitude" : place["latitude"],
      "longitude" : place["longitude"],
      "daily" : ["temperature_2m_max", "temperature_2m_min", "precipitation_probability_max"],
      "timezone" : "auto"
    },
    timeout=10
  )
  response.raise_for_status()
  data = response.json()

  return {"city" : place["name"], "daily" : data["daily"], "units" : data["daily_units"]}
