import json
import os
import time

from urllib.request import urlopen
import redis

LAP_CACHE_FILE = "cache/laps.json"
DRIVER_CACHE_FILE = "cache/drivers.json"

OPENF1_API = "https://api.openf1.org/v1"

# Kimi Antonelli
KIMI_NUM = 12

# How many times faster the replay will be
REPLAY_SPEED = 50

def download(path):
    with urlopen(OPENF1_API + path) as response:
        return json.load(response)

os.makedirs("cache", exist_ok=True)

if not os.path.exists(LAP_CACHE_FILE) or not os.path.exists(DRIVER_CACHE_FILE):
    # 2026 Mexico City Grand Prix Race Day
    sessions = download("/sessions?year=2026&country_name=Mexico&session_name=Race")
    session_key = sessions[0]["session_key"]

    laps = download(f"/laps?session_key={session_key}")
    with open(LAP_CACHE_FILE, "w") as file:
        json.dump(laps, file)
    drivers = download(f"/drivers?session_key={session_key}")
    with open(DRIVER_CACHE_FILE, "w") as file:
        json.dump(drivers, file)

with open(LAP_CACHE_FILE, "r") as file:
    laps = json.load(file)
with open(DRIVER_CACHE_FILE, "r") as file:
    drivers = json.load(file)

kimi_laps = []

for lap in laps:
    if lap["driver_number"] == KIMI_NUM:
        kimi_laps.append(lap)

r = redis.Redis(host="redis", port=6379)

for lap in kimi_laps:
    time.sleep(lap['lap_duration'] / REPLAY_SPEED)
    r.xadd("laps", {"data": json.dumps(lap)})
    print(f"--- Lap #{lap['lap_number']} ---")
    print(f"Start: {lap['date_start']}")
    print(f"Lap Time: {lap['lap_duration']} sec")