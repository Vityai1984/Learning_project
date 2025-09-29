# log_writer.py
# Writes logs to MongoDB or falls back to logs.json. Also includes a Mongo check function.

import json
from datetime import datetime
try:
    from pymongo import MongoClient
    from pymongo.errors import PyMongoError
    pymongo_available = True
except Exception:
    pymongo_available = False

# Remote access settings MongoDB
MONGO_URI = (
    "mongodb://ich_editor:verystrongpassword"
    "@mongo.itcareerhub.de/?readPreference=primary"
    "&ssl=false&authMechanism=DEFAULT&authSource=ich_edit"
)
MONGO_DB = "ich_edit"
MONGO_COLL = "final_project_110425_Kyselov"
LOG_FILE = "logs.json"


def check_mongo_connection(timeout_ms: int = 5000) -> bool:
    """Return True if MongoDB is reachable, False otherwise."""
    if not pymongo_available:
        return False
    try:
        client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=timeout_ms)
        client.admin.command("ping")
        client.close()
        return True
    except Exception:
        return False


def write_log(search_type: str, params: dict, results_count: int) -> bool:
    """Write a log entry. Return True if written to Mongo, False if fallback to file."""
    entry = {
        "timestamp": datetime.utcnow().isoformat(),
        "search_type": search_type,
        "params": params,
        "results_count": int(results_count),
    }
    # try mongo first
    if pymongo_available:
        try:
            client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
            client.admin.command("ping")
            db = client[MONGO_DB]
            coll = db[MONGO_COLL]
            coll.insert_one(entry)
            client.close()
            print("[log_writer] saved to MongoDB")  # debug/confirmation
            return True
        except Exception as exc:
            print(f"[log_writer] MongoDB write failed: {exc}")

    # fallback to file
    try:
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")
        print("[log_writer] saved to local logs.json (fallback)")
    except Exception as e:
        print("[log_writer] Failed to write log to file:", e)
    return False
