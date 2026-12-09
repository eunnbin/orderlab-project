"""Level 4: 주문 관리 API (app factory 구조)."""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from orderlab.pricing import subtotal


class OrderIn(BaseModel):
    price: int = Field(ge=0)
    quantity: int = Field(gt=0)


def create_app() -> FastAPI:
    app = FastAPI(title="OrderLab API")
    store: dict[int, int] = {}

    @app.post("/orders", status_code=201)
    def create_order(data: OrderIn):
        order_id = len(store) + 1
        store[order_id] = subtotal(data.price, data.quantity)
        return {"id": order_id, "subtotal": store[order_id]}

    @app.get("/orders")
    def list_orders():
        return [{"id": oid, "subtotal": value} for oid, value in store.items()]

    @app.get("/orders/{order_id}")
    def get_order(order_id: int):
        if order_id not in store:
            raise HTTPException(status_code=404, detail="Not found")
        return {"id": order_id, "subtotal": store[order_id]}

    return app
