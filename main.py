from fastapi import FastAPI, HTTPException
from pydantic import BaseModel,EmailStr, field_validator, Field
from typing import Optional
from datetime import datetime

app = FastAPI(title="My First API", version="1.0.0")

# In-memory store
items_db: dict = {}
next_id: int = 1

class ItemCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    price: float
    description: Optional[str] = None
    
    @field_validator('price')
    @classmethod
    def price_must_be_positive(cls, value):
        if value <= 0:
            raise ValueError('Price must be greater than zero')
        return round(value, 2)
    

class ItemResponse(BaseModel):
    id: int
    name: str
    price: float
    description: Optional[str] = None
    created_at: datetime
    

@app.get("/")
def root():
    return {"message": "API is running!", "version": "1.0.0"}


@app.get("/items", response_model=list[ItemResponse])
def list_items():
    return list(items_db.values())


@app.get("/items/{item_id}", response_model=ItemResponse)
def get_item(item_id: int):
    if item_id not in items_db:
        raise HTTPException(status_code=404, detail=f"Item {item_id} not found")
    return items_db[item_id]


@app.post("/items", response_model=ItemResponse, status_code=201)
def create_item(item: ItemCreate):
    global next_id
    new_item = {
        "id": next_id,
        "name": item.name,
        "price": item.price,
        "description": item.description,
        "created_at": datetime.utcnow()
    }
    items_db[next_id] = new_item
    next_id += 1
    return new_item


@app.delete("/items/{item_id}", status_code=204)
def delete_item(item_id: int):
    if item_id not in items_db:
        raise HTTPException(status_code=404, detail=f"Item {item_id} not found")
    del items_db[item_id]