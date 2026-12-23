import json
import requests

def get_weather(city):
  # First, we get city's name & its location
  response = requests.get(
    "https://geocoding-api.open-meteo.com/v1/search",
    params={
      "name" : city,
      "count" : 1
      },
    timeout=10
  )
  response.raise_for_status()
  geo = response.json()

  if "results" not in geo:
    return {"Error: " : "Invalid city's name!"}
  place = geo["results"][0]

  # Second, we get the city or locaiton's weather
  response = requests.get(
    "https://api.open-meteo.com/v1/forecast",
    params={
      "latitude" : place["latitude"],
      "longitude" : place["longitude"],
      "current" : ["temperature_2m", "relative_humidity_2m", "wind_speed_10m"],
      "timezone" : "auto"
    },
    timeout=10
  )
  response.raise_for_status()
  weather = response.json()

  return{
    "city" : place["name"],
    "current" : weather["current"]
  }


## testing geo : finding city's name
# response = requests.get("https://geocoding-api.open-meteo.com/v1/search", params={"name" : "Phnom Penh", "count" : 1}, timeout=10)
# geo = response.json()
# place = geo["results"][0]
# print(place)
# testing weather: finding city's weather
# response = requests.get(
#   "https://api.open-meteo.com/v1/forecast",
#   params={
#     "latitude" : place["latitude"],
#     "longitude" : place["longitude"],
#     "current" : ["temperature_2m", "relative_humidity_2m", "wind_speed_10m"]
#     },
#   timeout=10
#   )
# weather = response.json()
# print(weather["current"])
