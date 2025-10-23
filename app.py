from fastapi import FastAPI, HTTPException, Request
import logging
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
from config import API_HOST, API_PORT, DEBUG, MONGODB_URI, WHATSAPP_WEBHOOK_SECRET
from pymongo import MongoClient
from bson import ObjectId
import datetime

app = FastAPI(
    title="Job Aggregator API",
    description="API for aggregating and distributing job postings from various sources",
    version="1.0.0"
)

# Initialize Mongo client (used by webhook/messages endpoints)
_mongo_client = None
def get_mongo_client():
    global _mongo_client
    if _mongo_client is None:
        try:
            _mongo_client = MongoClient(MONGODB_URI, serverSelectionTimeoutMS=3000)
        except Exception:
            _mongo_client = None
    return _mongo_client


def oid_to_str(doc: dict) -> dict:
    d = dict(doc)
    if '_id' in d:
        d['_id'] = str(d['_id'])
    return d


# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Health check endpoint
@app.get("/health")
async def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    uvicorn.run("app:app", host=API_HOST, port=API_PORT, reload=DEBUG)


@app.post('/whatsapp/webhook')
async def whatsapp_webhook(request: Request):
    """Receive webhook POSTs for WhatsApp channel messages.

    Expected JSON body (example):
    {
      "channel_id": "0029Va6I79K...",
      "sender": "+123456789",
      "message": "New job posted: ...",
      "timestamp": "2025-10-12T12:34:56Z"
    }
    """
    # Simple token-based auth: require X-Webhook-Token header if secret configured
    if WHATSAPP_WEBHOOK_SECRET:
        token = request.headers.get('X-Webhook-Token')
        if not token or token != WHATSAPP_WEBHOOK_SECRET:
            raise HTTPException(status_code=401, detail='Invalid or missing webhook token')

    payload = await request.json()
    client = get_mongo_client()
    if client is None:
        raise HTTPException(status_code=500, detail="MongoDB client not available")
    db = client.get_database()
    collection = db.whatsapp_messages

    # Normalize/validate payload fields
    channel_id = payload.get('channel_id')
    message = payload.get('message')
    sender = payload.get('sender')
    ts = payload.get('timestamp')
    if not channel_id or not message:
        raise HTTPException(status_code=400, detail="channel_id and message are required")
    try:
        if ts:
            timestamp = datetime.datetime.fromisoformat(ts.replace('Z', '+00:00'))
        else:
            timestamp = datetime.datetime.utcnow()
    except Exception:
        timestamp = datetime.datetime.utcnow()

    doc = {
        'channel_id': channel_id,
        'sender': sender,
        'message': message,
        'timestamp': timestamp,
        'received_at': datetime.datetime.utcnow()
    }
    result = collection.insert_one(doc)
    return {"inserted_id": str(result.inserted_id)}


@app.get('/whatsapp/messages')
def whatsapp_messages(limit: int = 20):
    """Return recent WhatsApp channel messages from MongoDB.

    If MongoDB is unavailable, return an empty list instead of raising a server
    error. This keeps the dashboard responsive when the DB is down.
    """
    client = get_mongo_client()
    if client is None:
        logging.warning("MongoDB client not available - returning empty message list")
        return []
    try:
        db = client.get_database()
        collection = db.whatsapp_messages
        cursor = collection.find().sort('timestamp', -1).limit(limit)
        docs = [oid_to_str(d) for d in cursor]
        # convert datetimes to ISO strings
        for d in docs:
            for k, v in list(d.items()):
                if isinstance(v, (datetime.datetime,)):
                    d[k] = v.isoformat()
        return docs
    except Exception as e:
        # Log and return empty list so clients can continue to function
        logging.exception("Error while fetching WhatsApp messages from MongoDB: %s", e)
        return []