from pydantic import BaseModel
from typing import Optional, List
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from database import Base
from datetime import datetime
import pytz

# Modelos SQLAlchemy para DB
class ProductDB(Base):
    __tablename__ = "products"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    description = Column(Text)
    price = Column(Float, nullable=False)
    categoryId = Column(String(255), nullable=False)  # Asumiendo string, ajustar si es FK

class CategoryDB(Base):
    __tablename__ = "categories"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    description = Column(Text)
    parentId = Column(Integer, ForeignKey('categories.id'), nullable=True)

class ReviewDB(Base):
    __tablename__ = "reviews"
    id = Column(Integer, primary_key=True, index=True)
    productId = Column(Integer, ForeignKey('products.id'), nullable=False)
    userId = Column(String(255), nullable=False)  # Asumiendo string
    username = Column(String(255), nullable=False)
    rating = Column(Float, nullable=False)
    comment = Column(Text)
    createdAt = Column(DateTime, default=datetime.now(pytz.UTC))
    updatedAt = Column(DateTime, nullable=True)

# Modelos Pydantic para API

class UserRequest(BaseModel):
    username: str
    email: str

class UserResponse(UserRequest):
    id: int
    created_at: str

class Product(BaseModel):
    name: str
    description: str
    price: float
    categoryId: str

class ProductResponse(Product):
    id: int

class Category(BaseModel):
    name: str
    description: str
    parentId: Optional[int] = None

class CategoryResponse(Category):
    id: int
    children: Optional[List['CategoryResponse']] = None

class Review(BaseModel):
    productId: int
    userId: str
    username: str
    rating: float
    comment: str

class ReviewResponse(Review):
    id: int
    createdAt: str
    updatedAt: Optional[str] = None

