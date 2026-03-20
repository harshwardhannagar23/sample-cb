# Buggy Multi-Service Sample Codebase

This codebase contains two FastAPI services designed to be "buggy" for testing self-healing systems.

## Services

1.  **Order Service (`port 8000`)**: Processes orders and checks inventory.
2.  **Inventory Service (`port 8001`)**: Manages product stock.

## Known Bugs

### Order Service
*   **Intermittent RuntimeError**: About 20% of requests to `POST /orders` fail with a "Low-level database connection failure".
*   **Intermittent 503 Service Unavailable**: If the Inventory Service is down or returns an error, this service bubbles up a 503 or 502.

### Inventory Service
*   **Deterministic ValueError**: Requesting `item_id=999` always causes a critical format exception.
*   **Intermittent AttributeError**: About 10% of requests fail due to an invalid attribute access (`None.get_attribute()`).

## How to Run

### Using Docker Compose
```bash
docker-compose up --build
```

### Manual Run (Local)
You will need `python 3.9+` and `pip install fastapi uvicorn httpx`.

**Start Inventory Service:**
```bash
cd inventory_service
uvicorn main:app --port 8001
```

**Start Order Service:**
```bash
cd order_service
export INVENTORY_SERVICE_URL=http://localhost:8001
uvicorn main:app --port 8000
```

## MongoDB Integration

This codebase now includes MongoDB for centralized log storage.

### Import Logs to MongoDB
1.  **Start MongoDB**:
    ```bash
    docker-compose up -d mongodb
    ```
2.  **Install dependencies**:
    ```bash
    pip install pymongo
    ```
3.  **Run the import script**:
    ```bash
    python3 import_logs.py
    ```
    This script parses the `.log` files in the `logs/` directory and inserts them into the `log_db.logs` collection. It correctly handles multi-line stack traces by appending them to the relevant log entry.

## Logs
Logs are written to the `./logs` directory and can be imported to MongoDB using the script above.
