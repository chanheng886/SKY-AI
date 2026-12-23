import json
import requests

def get_weather(city):
  # First, we get city's name & its location
  response = requests.get("https://geocoding-api.open-meteo.com/v1/search", params={"name" : city, "count" : 1}, timeout=10)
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
      "current" : ["time", "wind_speed_10m", "temperature_2m"]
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
response = requests.get("https://geocoding-api.open-meteo.com/v1/search", params={"name" : "Phnom Penh", "count" : 1}, timeout=10)
geo = response.json()
place = geo["results"]
print(place)
# testing weather: finding city's weather
response = requests.get(
  "https://api.open-meteo.com/v1/forecast",
  params={
    "latitude" : place["latitude"],
    "longitude" : place["longitude"],
    "current" : ["time", "interval", "temperature_2m", "wind_speed_10m"]
    },
  timeout=10
  )
weather = response.json()
print(weather)

# testing_api = "https://geocoding-api.open-meteo.com/v1/search"
# response = requests.get(url=testing_api, params={"name" : "Phnom Penh", "count" : 1}).json()
# print(json.dumps(response, indent=2))
