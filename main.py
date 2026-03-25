from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel,EmailStr, field_validator, Field
from typing import Optional
from datetime import datetime
from sqlalchemy.orm import Session
import models
from database import get_db, engine


models.base.metadata.create_all(bind=engine)

app = FastAPI(title="My First API", version="2.0.0")

# # In-memory store
# items_db: dict = {}
# next_id: int = 1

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
    model_config = {'from_attributes': True}

    id: int
    name: str
    price: float
    description: Optional[str] = None
    created_at: datetime


class ItemUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    price: Optional[float] = None
    description: Optional[str] = None
    
    @field_validator('price', mode='before')
    @classmethod
    def price_must_be_positive(cls, value):
        if value is not None and value <= 0:
            raise ValueError('Price must be greater than zero')
        return round(value, 2) if value is not None else None


@app.get("/")
def root():
    return {"message": "API is running!", "version": "2.0.0"}


@app.get("/items", response_model=list[ItemResponse])
def list_items(skip: int = 0, limit: int = 10, db: Session = Depends(get_db)):
    if limit > 100:
        raise HTTPException(status_code=400, detail="Limit cannot exceed 100")
    return db.query(models.Item).offset(skip).limit(limit).all()


@app.get("/items/{item_id}", response_model=ItemResponse)
def get_item(item_id: int, db: Session = Depends(get_db)):
    item = db.query(models.Item).filter(models.Item.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail=f"Item {item_id} not found")
    return item


@app.post("/items", response_model=ItemResponse, status_code=201)
def create_item(item: ItemCreate, db: Session = Depends(get_db)):
    db_item = models.Item(**item.model_dump())
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    return db_item
       


@app.delete("/items/{item_id}", status_code=204)
def delete_item(item_id: int, db: Session = Depends(get_db)):
    item = db.query(models.Item).filter(models.Item.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail=f"Item {item_id} not found")
    db.delete(item)
    db.commit()
       
       
@app.put("/items/{item_id}", response_model=ItemResponse)
def update_item(item_id: int, item: ItemUpdate, db: Session = Depends(get_db)):
    db_item = db.query(models.Item).filter(models.Item.id == item_id).first()
    if not db_item:
        raise HTTPException(status_code=404, detail=f"Item {item_id} not found")
    
    update_data = item.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_item, field, value)
    
    db.commit()
    db.refresh(db_item)
    return db_item
       