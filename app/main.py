
import asyncio
import random

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from prometheus_fastapi_instrumentator import Instrumentator
from prometheus_client import Counter

app = FastAPI(title="Orders API")

orders = []
orders_created = Counter(
    "orders_created_total",
    "Total number of orders created"
)

chaos = {
    "error_rate": 0.0,
    "latency_ms": 0
}


class Order(BaseModel):
    item: str
    quantity: int


@app.middleware("http")
async def simulate_failure(request, call_next):
    # Keep chaos controls and metrics accessible.
    if request.url.path.startswith(("/chaos", "/metrics")):
        return await call_next(request)

    if chaos["latency_ms"] > 0:
        await asyncio.sleep(chaos["latency_ms"] / 1000)

    if random.random() < chaos["error_rate"]:
        from fastapi.responses import JSONResponse
        return JSONResponse(
            status_code=500,
            content={"error": "Simulated server failure"}
        )

    return await call_next(request)


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.get("/orders")
def get_orders():
    return orders


@app.post("/orders")
def create_order(order: Order):
    new_order = {
        "id": len(orders) + 1,
        "item": order.item,
        "quantity": order.quantity
    }
    orders.append(new_order)
    orders_created.inc()
    return new_order


@app.post("/chaos/errors")
def inject_errors(rate: float = 0.3):
    if not 0 <= rate <= 1:
        raise HTTPException(
            status_code=400,
            detail="Rate must be between 0 and 1"
        )
    chaos["error_rate"] = rate
    return {"error_rate": rate}


@app.post("/chaos/latency")
def inject_latency(ms: int = 1500):
    if not 0 <= ms <= 10000:
        raise HTTPException(
            status_code=400,
            detail="Latency must be between 0 and 10000"
        )
    chaos["latency_ms"] = ms
    return {"latency_ms": ms}


@app.post("/chaos/reset")
def reset_chaos():
    chaos["error_rate"] = 0.0
    chaos["latency_ms"] = 0
    return {"status": "normal"}


Instrumentator().instrument(app).expose(app)
