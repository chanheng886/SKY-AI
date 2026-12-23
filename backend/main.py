import os
import requests
from dotenv import load_dotenv
from fastapi import HTTPException, FastAPI
from pydantic import BaseModel, Field
from fastapi.responses import FileResponse
from pathlib import Path
from fastapi.middleware.cors import CORSMiddleware
from weather import get_weather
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
system_text = "You are an proffestional weather reporter, don't answer if user asking else about weather, reply in at most 3 sentences"
index_file =Path(__file__).resolve().parent.parent / "frontend" / "index.html"

# print(json.dumps())

class ChatRequest(BaseModel):
  message: str = Field(max_length=200)
  history: list = Field(default=[], max_length=10)

@app.get("/")
def home():
  return FileResponse(index_file)

@app.post("/chat")
def chat(request: ChatRequest):
  body = {
    "contents" : request.history + [{"role" : "user", "parts" : [{"text" : request.message}]}],
    # SYSTEM_INSTRUCTION: Show about AI Behavior
    "system_instruction" : {"parts" : [{"text" : system_text}]},
    "functionDeclarations" : [
      {"name" : "get_weather",
       "description" : "Gets the current temperature for a given location",
       "parameters" : {
         "type" : "object",
         "properties" : {
           "location" : {
             "type" : "string",
             "description" : "The city name, e.g Phnom Penh"
           },
           "required" :["city"]
         }
       }
       }
    ]
  }
  response = requests.post(url, headers={"x-goog-api-key" : api_key}, json=body, timeout=60)
  # print(json.dumps(response, indent=2))

  if response.status_code != 200:
    print(response.text)
    raise HTTPException(status_code=502, detail="AI service error!")

  parts =response.json()["candidates"][0]["content"]["parts"]
  return{"reply" : "".join(p.get("text", "") for p in parts)}

# testbody = {
#   "contents" : {"role" : "user", "parts" : [{"text" : "Hello"}]}
# }

# test = requests.post(url, headers={"x-goog-api-key" : api_key}, json=testbody, timeout=60).json()
# print(json.dumps(test))
