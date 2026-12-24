import os
import requests
from dotenv import load_dotenv
from fastapi import HTTPException, FastAPI, Depends
from pydantic import BaseModel, Field
from fastapi.responses import FileResponse
from pathlib import Path
from fastapi.middleware.cors import CORSMiddleware
from weather import get_weather
from get_forcast import get_forcast
from limiter import limit
from safety import search_safety
import json

load_dotenv()
app = FastAPI()
app.add_middleware(
  CORSMiddleware,
  allow_origins=["*"],
  allow_methods=["*"],
  allow_headers=["*"]
)

api_key = os.getenv("GEMINI_API_KEY")
model = os.getenv("GEMINI_MODEL")
url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
header = {"x-goog-api-key" : api_key}
system_text = "You are a professional weather reporter. Answer questions about weather and weather safety, including floods, lightning and heat. For any safety question, call search_safety first and base your answer on its tips. Politely decline other topics. Reply in at most 3 sentences."

index_file =Path(__file__).resolve().parent.parent / "frontend" / "index.html"

weather_tool = {
    "functionDeclarations" : {
      "name" : "get_weather",
      "description" : "Gets the weather for a requested city.",
      "parameters" : {
        "type" : "object",
        "properties" : {
          "city" : {
            "type" : "string",
            "description" : "The city or province, e.g. Phnom Penh or Banteay Meanchey"
          }
        },
        "required" : ["city"]
      }
    }
  }

forcast_tool = {
  "functionDeclarations" : {
    "name" : "get_forcast",
    "description" : "Gets the daily forecast for a city, starting today. Use for tomorrow or later.",
    "parameters" : {
      "type" : "object",
      "properties" : {
        "city" : {
          "type" : "string",
          "description" : "The city or province, e.g. Phnom Penh or Banteay Meanchey"
        }
      },
      "required" : ["city"]
    }
  }
}

safety_text_tool = {
  "functionDeclarations" : {
    "name" : "search_safety",
    "description" : "Gets safety tips. Use for questions about what to do during a flood, lightning or heat.",
    "parameters" : {
      "type" : "object",
      "properties" : {
        "topic" : {
          "type" : "string",
          "description" : "flood, lightning or heat"
        }
      },
      "required" : ["topic"]
    }
  }
}

functions ={"get_weather" : get_weather, "get_forcast" : get_forcast, "search_safety" : search_safety}

class ChatRequest(BaseModel):
  # declare variable
  message: str = Field(max_length=200) # decalre as string with max lenght = 200
  history: list = Field(default=[], max_length=10) # decare as list with max length = 10

@app.get("/")
def home():
  return FileResponse(index_file)

def ask_sky(body):
  try:
    response = requests.post(url, headers = header, json = body, timeout=60)
  except requests.RequestException as e:
    print("Sky network error: ", e)
    raise HTTPException(status_code=502, detail="AI Service errors!")
  if response.status_code != 200:
    print(response.text)
    raise HTTPException(status_code=502, detail="AI Service errors!")
  return response.json()["candidates"][0]["content"]

# This function is to call function from weather and forcast
def run_function(call):
  print("FUNCTION CALL: ", call["name"], call["args"])
  try:
    result = functions[call["name"]](**call["args"])
  except requests.RequestException as e:
    print("Weather function error: ", e)
    result = {"Error: " : "Weather function error!"}
  print("FUNCTION RESPONSE: ", result)
  return{"functionResponse" : {"name" : call["name"], "id" : call["id"], "response" : result}}


@app.post("/chat", dependencies=[Depends(limit)])
def chat(request: ChatRequest):
  contents = request.history + [{"role" : "user", "parts" : [{"text" : request.message}]}]
  body = {
    "contents" : contents,
    # SYSTEM_INSTRUCTION: Show about AI Behavior
    "system_instruction" : {"parts" : [{"text" : system_text}]},
    "tools" : [weather_tool, forcast_tool, safety_text_tool]
  }

  for _ in range(5):
    message = ask_sky(body)
    contents.append(message)
    calls =[p["functionCall"] for p in message["parts"] if "functionCall" in p]

    if not calls:
      return {"reply" : "".join(p.get("text", "") for p in message["parts"])}

    contents.append({"role" : "user", "parts" : [run_function(c) for c in calls]})
  raise HTTPException(status_code=502, detail="Too many function calls")
