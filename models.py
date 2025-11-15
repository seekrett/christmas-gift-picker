# MODELS.PY

# ---------- import statements ----------
from pydantic import BaseModel, Field
from bson import ObjectId
from typing import Optional
# ---------------------------------------


'''
GiftRequest model includes:
- recipient: str - The category of the gift recipient (e.g., "friend", "family", "colleague", "anyone").
- giftType: str - The type of gift (e.g., "tech", "clothing", "books").
- budget: float - The maximum budget for the gift.
This model is a request from the user to get gift suggestions based on these criteria,
from which the API will return a list of suitable gifts.
'''
class GiftRequest(BaseModel):
    recipient: str
    giftType: str
    budget: float
    isDiy: bool

'''
GiftIntDB represents the structure of a gift document as stored in the MongoDB database.
It includes all fields stored in the database, including the MongoDB-specific _id field.
'''
class GiftInDB(BaseModel):
    id: str = Field(..., alias="_id")
    name: str
    description: str
    price: float
    recipientCategory: str
    giftType: str
    isDiy: bool
    genericSearchQuery: Optional[str] = None # <-- NEW FIELD
    
    class Config:
        populate_by_name = True
        json_encoders = {ObjectId: str}
        from_attributes = True 

'''
GiftSuggestion model includes:
- name: str - The name of the suggested gift.
- description: str - A brief description of the suggested gift.
- price: float - The price of the suggested gift.
- source: str - The source of the gift suggestion (e.g., "Our Workshop", "Web Search").
- genericSearchQuery: Optional[str] - A generic search query related to the gift suggestion.
This model is used to format the gift suggestions sent back to the user.
'''
class GiftSuggestion(BaseModel):
    name: str
    description: str
    price: float
    source: str
    genericSearchQuery: Optional[str] = None