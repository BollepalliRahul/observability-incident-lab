
import asyncio
import random

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from prometheus_client import Counter
from prometheus_fastapi_instrumentator import Instrumentator

app = FastAPI(title="Orders API", version="1.1.0")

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
    quantity: int = Field(gt=0)


async def apply_chaos():
    if chaos["latency_ms"] > 0:
        await asyncio.sleep(chaos["latency_ms"] / 1000)

    if random.random() < chaos["error_rate"]:
        raise HTTPException(
            status_code=500,
            detail="Simulated server failure"
        )


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.get("/orders")
async def get_orders():
    await apply_chaos()
    return orders


@app.post("/orders")
async def create_order(order: Order):
    await apply_chaos()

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
        raise HTTPException(400, "Rate must be between 0 and 1")

    chaos["error_rate"] = rate
    return {"error_rate": rate}


@app.post("/chaos/latency")
def inject_latency(ms: int = 1500):
    if not 0 <= ms <= 10000:
        raise HTTPException(400, "Latency must be between 0 and 10000")

    chaos["latency_ms"] = ms
    return {"latency_ms": ms}


@app.post("/chaos/reset")
def reset_chaos():
    chaos["error_rate"] = 0.0
    chaos["latency_ms"] = 0

    return {"status": "normal"}


Instrumentator().instrument(app).expose(app)
