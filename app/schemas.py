from pydantic import BaseModel, Field
from typing import List

class UserCreate(BaseModel):
    email: str
    full_name: str

class ProductCreate(BaseModel):
    sku: str
    name: str
    price: float = Field(gt=0)
    stock: int = Field(ge=0)

class OrderItemCreate(BaseModel):
    product_id: int
    quantity: int = Field(gt=0)

class OrderCreate(BaseModel):
    user_id: int
    items: List[OrderItemCreate]