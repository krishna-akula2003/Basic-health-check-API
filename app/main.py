import os
import socket
import time
from fastapi import FastAPI, HTTPException
import redis

app = FastAPI(title="Production Platform API")
START_TIME = time.time()
REDIS_HOST = os.getenv("REDIS_HOST", "redis")

def get_redis():
    return redis.Redis(host=REDIS_HOST, port=6379, socket_connect_timeout=1, decode_responses=True)

@app.get("/health")
def health():
    return {"status": "healthy", "container_id": socket.gethostname(), "uptime_sec": round(time.time() - START_TIME, 2)}

@app.get("/ready")
def ready():
    try:
        r = get_redis()
        r.ping()
        return {"status": "ready", "redis": "connected"}
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"Dependency unavailable: {str(e)}")

@app.get("/api/hits")
def hit_counter():
    try:
        r = get_redis()
        count = r.incr("page_hits")
        return {"hits": count, "served_by": socket.gethostname()}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
