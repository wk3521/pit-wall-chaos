import os
import json
import redis
import psycopg

r = redis.Redis(host="redis", port=6379, decode_responses=True)

db = psycopg.connect(
    host="postgres",
    dbname="pitwall",
    user="postgres",
    password=os.environ["POSTGRES_PASSWORD"],
    autocommit=True
)

try:
    # create stream and consumer group
    r.xgroup_create("laps", "workers", id="0", mkstream=True)
except redis.ResponseError:
    pass

def save_lap(message_id, fields):
    lap = json.loads(fields["data"])

    db.execute(
        "INSERT INTO laps (session_key, driver_number, lap_number, date_start, lap_duration) "
        "VALUES (%s, %s, %s, %s, %s) "
        "ON CONFLICT (session_key, driver_number, lap_number) DO NOTHING",
        (lap["session_key"], lap["driver_number"], lap["lap_number"], lap["date_start"], lap["lap_duration"]),
    )

    r.xack("laps", "workers", message_id)
    print(f"Received Lap #{lap['lap_number']}")

# process pending (not acknowledged) laps
while True:
    messages = r.xreadgroup("workers", "worker-1", {"laps": "0"}, count=1)
    stream, entries = messages[0]
    if not entries:
        break
    for message_id, fields in entries:
        save_lap(message_id, fields)

# process new laps
while True:
    # consumer in consumer group process each lap
    messages = r.xreadgroup("workers", "worker-1", {"laps": ">"}, count=1, block=5000)

    for stream, entries in messages:
        for message_id, fields in entries:
            save_lap(message_id, fields)