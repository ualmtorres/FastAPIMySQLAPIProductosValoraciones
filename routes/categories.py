from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from typing import List
from models import Category, CategoryResponse, CategoryDB
from database import get_db

router = APIRouter()

# Route to create a new category
@router.post("/", response_model=CategoryResponse, status_code=201)
async def create_category(category: Category, db: Session = Depends(get_db)):
    category_db = CategoryDB(**category.dict())
    db.add(category_db)
    db.commit()
    db.refresh(category_db)
    return CategoryResponse(id=category_db.id, **category.dict())

# Route to get all categories
@router.get("/", response_model=List[CategoryResponse])
async def get_categories(db: Session = Depends(get_db)):
    categories = db.query(CategoryDB).all()
    return [CategoryResponse(id=c.id, name=c.name, description=c.description, parentId=c.parentId) for c in categories]

# Route to get a category by ID
@router.get("/{id}", response_model=CategoryResponse)
async def get_category(id: int, db: Session = Depends(get_db)):
    category = db.query(CategoryDB).filter(CategoryDB.id == id).first()
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")
    return CategoryResponse(id=category.id, name=category.name, description=category.description, parentId=category.parentId)

# Route to update a category by ID
@router.put("/{id}", response_model=CategoryResponse)
async def update_category(id: int, category: Category, db: Session = Depends(get_db)):
    category_db = db.query(CategoryDB).filter(CategoryDB.id == id).first()
    if not category_db:
        raise HTTPException(status_code=404, detail="Category not found")
    for key, value in category.dict().items():
        setattr(category_db, key, value)
    db.commit()
    db.refresh(category_db)
    return CategoryResponse(id=category_db.id, **category.dict())

# Route to delete a category by ID
@router.delete("/{id}", status_code=200)
async def delete_category(id: int, db: Session = Depends(get_db)):
    category = db.query(CategoryDB).filter(CategoryDB.id == id).first()
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")
    db.delete(category)
    db.commit()
    return {"message": "Category deleted"}