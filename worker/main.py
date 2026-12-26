import json
import redis

r = redis.Redis(host="redis", port=6379, decode_responses=True)

try:
    r.xgroup_create("laps", "workers", id="0", mkstream=True)
except redis.ResponseError:
    pass

while True:
    messages = r.xreadgroup("workers", "worker-1", {"laps": ">"}, count=1, block=5000)
    for stream, entries in messages:
        for message_id, fields in entries:
            lap = json.loads(fields["data"])
            print(f"Received Lap #{lap['lap_number']}")
