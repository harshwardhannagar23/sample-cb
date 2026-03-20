import re
import os
from pymongo import MongoClient
from datetime import datetime

# MongoDB Configuration
# NOTE: Replace <db_password> with your actual password in the environment variable or script.
DEFAULT_URI = "mongodb+srv://harshwardhannagar_db_user:<db_password>@samplecb.jfwdeou.mongodb.net/?appName=samplecb"
MONGO_URI = os.getenv("MONGO_URI", DEFAULT_URI)
DB_NAME = "log_db"
COLLECTION_NAME = "logs"

# Log directory
LOG_DIR = "/home/user/Desktop/sample cb/logs"

def parse_log_line(line):
    # Matches: 2026-03-20 11:51:18 [LEVEL] service-name: message
    match = re.match(r"^(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}) \[(\w+)\] ([\w-]+): (.*)$", line)
    if match:
        return {
            "timestamp": datetime.strptime(match.group(1), "%Y-%m-%d %H:%M:%S"),
            "level": match.group(2),
            "service": match.group(3),
            "message": match.group(4),
            "raw_log": line.strip()
        }
    return None

def import_logs():
    client = MongoClient(MONGO_URI)
    db = client[DB_NAME]
    collection = db[COLLECTION_NAME]
    
    for filename in os.listdir(LOG_DIR):
        if not filename.endswith(".log"):
            continue
            
        filepath = os.path.join(LOG_DIR, filename)
        print(f"Processing {filename}...")
        
        with open(filepath, "r") as f:
            current_log = None
            for line in f:
                parsed = parse_log_line(line)
                if parsed:
                    if current_log:
                        collection.insert_one(current_log)
                    current_log = parsed
                else:
                    # This is likely a stack trace or part of a multi-line message
                    if current_log:
                        current_log["message"] += "\n" + line.strip()
                        current_log["raw_log"] += "\n" + line.strip()
            
            # Insert the last log entry
            if current_log:
                collection.insert_one(current_log)

    print("Import complete.")

if __name__ == "__main__":
    try:
        import_logs()
    except Exception as e:
        print(f"Error: {e}")
        print("\nNote: Make sure MongoDB is running or update MONGO_URI.")
