import logging
import random
import os
from fastapi import FastAPI, HTTPException

# Configure logging
LOG_FILE = "/app/logs/inventory_service.log"
os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger("inventory-service")

app = FastAPI(title="Inventory Service")

# Mock database
mock_inventory = {
    "101": 50,
    "102": 20,
    "103": 0,
    "999": 100 # Special ID for bug
}

@app.get("/")
async def root():
    logger.info("Root endpoint called")
    return {"message": "Inventory Service is running"}

@app.get("/inventory/{item_id}")
async def get_inventory(item_id: str):
    logger.info(f"Checking inventory for item {item_id}")

    # Bug 3: Specific ID causes crash (ValueError)
    if item_id == "999":
        logger.error(f"Critical error processing item {item_id} - format invalid")
        raise ValueError("System-wide invalid format exception for ID 999")

    # Bug 4: Random AttributeError
    if random.random() < 0.1:
        logger.error("Unexpected attribute access failure")
        None.get_attribute() # This will raise AttributeError

    stock = mock_inventory.get(item_id, 10) # Default to 10 if not found
    logger.info(f"Stock for item {item_id}: {stock}")
    return {"item_id": item_id, "stock": stock}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
