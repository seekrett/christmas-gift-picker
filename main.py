# MAIN.PY

# ---------- import statements ----------
from fastapi import FastAPI, HTTPException
from pymongo import MongoClient
from typing import List
import os                    
from dotenv import load_dotenv
import certifi
from bson import ObjectId

from models import GiftRequest, GiftInDB, GiftSuggestion
# ---------------------------------------


# ---------- SET UP FASTAPI AND MONGODB ----------
load_dotenv()
app = FastAPI()

MONGO_CONNECTION_STRING = os.getenv("MONGO_CONNECTION_STRING")
if not MONGO_CONNECTION_STRING:
    raise ValueError("MONGO_URI environment variable not found. Please create a .env file.")
client = MongoClient(MONGO_CONNECTION_STRING, tls=True, tlsAllowInvalidCertificates=True)

db = client.giftPickerDb
gift_collection = db.gifts
# -----------------------------------------------


# ---------- CREATE API ENDPOINTS ----------

# root endpoint
@app.get("/")
async def read_root():
    return {"message": "Welcome to the Christmas Gift Picker API!"}

# get gift suggestion endpoint
@app.post("/api/gifts/suggest", response_model=List[GiftSuggestion])
async def get_gift_suggestions(request: GiftRequest):
    """
    This is the main "brain". It ALWAYS searches MongoDB.
    It uses 'isDiy' to decide WHAT to search for.
    """
    try:
        search_categories = ["anyone"]
        if request.recipient.lower() != "anyone":
            search_categories.append(request.recipient)
        
        # --- QUERY ---
        query = {
            "recipientCategory": { "$in": search_categories },
            "giftType": request.giftType,
            "price": { "$lte": request.budget },
            "isDiy": request.isDiy
        }

        # Find gifts in Mongo
        gifts_cursor = gift_collection.find(query)
        
        # Convert Mongo documents into our unified GiftSuggestion response
        suggestions = []
        for gift_data in gifts_cursor:
            try:
                # Convert ObjectId to string before validation
                if "_id" in gift_data and isinstance(gift_data["_id"], ObjectId):
                    gift_data["_id"] = str(gift_data["_id"])
                
                # Convert dict from mongo into our Pydantic DB model
                gift_db = GiftInDB.model_validate(gift_data)
                
                # Convert our DB model into the final unified response model
                suggestions.append(
                    GiftSuggestion(
                        name=gift_db.name,
                        description=gift_db.description,
                        price=gift_db.price,
                        source="Our Workshop" if gift_db.isDiy else "Web Search",
                        genericSearchQuery=gift_db.genericSearchQuery
                    )
                )
            except Exception as e:
                print(f"Error processing gift document: {e}")
                print(f"Document: {gift_data}")
                continue
        
        return suggestions
    except Exception as e:
        print(f"Error in get_gift_suggestions: {e}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")