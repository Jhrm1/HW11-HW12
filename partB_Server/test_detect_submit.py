# test_detect_submit.py — three checks: alive, successful predict, rejection
import requests

BASE = "http://127.0.0.1:8000"

# 1. Alive
print("health:", requests.get(f"{BASE}/health", timeout=10).json())
print()

# 2. Successful /predict — a real image file must be sent multipart, not JSON
with open("sample_astronaut.jpg", "rb") as f:
    r = requests.post(f"{BASE}/detect",
                      files={"file": ("sample_astronaut.jpg", f, "image/jpeg")},
                      timeout=60)
print("success ->", r.status_code)
body = r.json()
print(f"  {body['width']}x{body['height']} in {body['seconds']:.2f}s, "
      f"{len(body['detections'])} detections")
for d in body["detections"][:3]:
    print(f"  {d['label']:<12} {d['score']:.2f}  box={d['box']}")
print()

# 3. A bad request — no file at all. FastAPI's schema answers 422 for free.
r = requests.post(f"{BASE}/detect", timeout=10)
print("bad (no file)    ->", r.status_code,
      "(rejected by the schema, before our code ran)")
print("  detail:", r.json()["detail"][0]["msg"])

# 4. A file that is not an image. Our own check answers 400.
r = requests.post(f"{BASE}/detect",
                  files={"file": ("notes.txt", b"just text", "text/plain")},
                  timeout=10)
print("bad (not image)  ->", r.status_code,
      "(rejected by the check we wrote)")
print("  detail:", r.json().get("detail"))