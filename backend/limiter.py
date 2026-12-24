import time
from fastapi import Request, HTTPException
from threading import Lock

PER_VISITOR = 5
EVERYONE=30
WINDOW=60

hits = {}
lock = Lock()

def limit(request: Request):
  forwarded = request.headers.get("x-forwarded-for")
  ip = forwarded.split(",")[0].strip() if forwarded else request.client.host
  now = time.time()

  with lock:
    for key in list(hits):
      hits[key] = [t for t in hits[key] if now -t < WINDOW]
      if not hits[key]:
        del hits[key]

    total = sum(len(times) for times in hits.values())
    if len(hits.get(ip, [])) >= PER_VISITOR or total >= EVERYONE:
      raise HTTPException(status_code=429, detail="Too many request, please wait for a minutes!")
    hits.setdefault(ip, []).append(now)
