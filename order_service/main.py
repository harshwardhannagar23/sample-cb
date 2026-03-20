import logging
import random
import time
from fastapi import FastAPI, HTTPException
import httpx
import os

# Configure logging
LOG_FILE = "/app/logs/order_service.log"
os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger("order-service")

app = FastAPI(title="Order Service")

INVENTORY_SERVICE_URL = os.getenv("INVENTORY_SERVICE_URL", "http://inventory-service:8001")

@app.get("/")
async def root():
    logger.info("Root endpoint called")
    return {"message": "Order Service is running"}

@app.post("/orders")
async def create_order(item_id: str, quantity: int):
    logger.info(f"Creating order for item {item_id} with quantity {quantity}")
    
    # Bug 1: Intermittent 500 error (Simulated Database Timeout)
    if random.random() < 0.2:
        logger.error("Database connection timeout occurred!")
        raise RuntimeError("Low-level database connection failure")

    # Bug 2: Intermittent dependency failure
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{INVENTORY_SERVICE_URL}/inventory/{item_id}")
            if response.status_code != 200:
                logger.warning(f"Inventory service returned {response.status_code} for item {item_id}")
                raise HTTPException(status_code=502, detail="Inventory service error")
            
            inventory_data = response.json()
            if inventory_data["stock"] < quantity:
                logger.info(f"Insufficient stock for item {item_id}")
                return {"status": "rejected", "reason": "insufficient stock"}
            
    except httpx.RequestError as exc:
        logger.error(f"An error occurred while requesting {exc.request.url!r}. Traceback: {exc}")
        raise HTTPException(status_code=503, detail="Inventory service unavailable")

    logger.info(f"Order created successfully for item {item_id}")
    return {"status": "success", "item_id": item_id, "quantity": quantity}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
