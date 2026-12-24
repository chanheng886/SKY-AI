from pathlib import Path

FILE = Path(__file__).resolve().parent / "safety.txt"

def search_safety(topic):
  pieces =FILE.read_text(encoding="utf-8").split("\n\n")

  found = [p.strip() for p in pieces if p.split(":")[0].strip().lower() in topic.lower()]

  if not found:
    return {"error" : "No safety tips for this topic"}
  return{"tips" : found}

if __name__== "__main__":
  print(search_safety("flood"))
