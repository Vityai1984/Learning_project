# log_stats.py
# Statistics helpers: top_searches, last_unique_searches (Mongo or file fallback)
import json
from collections import Counter
try:
    from pymongo import MongoClient
    pymongo_available = True
except Exception:
    pymongo_available = False

# Настройки для удаленного MongoDB
MONGO_URI = (
    "mongodb://ich_editor:verystrongpassword"
    "@mongo.itcareerhub.de/?readPreference=primary"
    "&ssl=false&authMechanism=DEFAULT&authSource=ich_edit"
)
MONGO_DB = "ich_edit"
MONGO_COLL = "final_project_110425_Kyselov"
LOG_FILE = "logs.json"

def top_searches(limit: int = 5):
    if pymongo_available:
        try:
            client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
            client.admin.command('ping')
            db = client[MONGO_DB]
            coll = db[MONGO_COLL]
            pipeline = [
                {"$group": {"_id": {"search_type": "$search_type", "params": "$params"}, "count": {"$sum": 1}}},
                {"$sort": {"count": -1}},
                {"$limit": limit}
            ]
            res = list(coll.aggregate(pipeline))
            client.close()
            return res
        except Exception as e:
            print(f"[log_stats] MongoDB query failed: {e}")
    # fallback to file
    counts = Counter()
    try:
        with open(LOG_FILE, 'r', encoding='utf-8') as f:
            for line in f:
                item = json.loads(line)
                key = (item.get('search_type'), json.dumps(item.get('params'), sort_keys=True))
                counts[key] += 1
        return counts.most_common(limit)
    except Exception as e:
        print(f"[log_stats] File query failed: {e}")
        return []

def last_unique_searches(limit: int = 5):
    if pymongo_available:
        try:
            client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
            client.admin.command('ping')
            db = client[MONGO_DB]
            coll = db[MONGO_COLL]
            pipeline = [
                {"$sort": {"timestamp": -1}},
                {"$group": {"_id": {"search_type": "$search_type", "params": "$params"}, "doc": {"$first": "$$ROOT"}}},
                {"$replaceRoot": {"newRoot": "$doc"}},
                {"$limit": limit}
            ]
            res = list(coll.aggregate(pipeline))
            client.close()
            return res
        except Exception as e:
            print(f"[log_stats] MongoDB query failed: {e}")
    # fallback to file
    try:
        seen = set()
        unique = []
        with open(LOG_FILE, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        for line in reversed(lines):
            item = json.loads(line)
            key = (item.get('search_type'), json.dumps(item.get('params'), sort_keys=True))
            if key not in seen:
                seen.add(key)
                unique.append(item)
            if len(unique) >= limit:
                break
        return unique
    except Exception as e:
        print(f"[log_stats] File query failed: {e}")
        return []
