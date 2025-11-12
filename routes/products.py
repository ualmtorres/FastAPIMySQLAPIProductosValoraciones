from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from typing import Optional, List
from models import Product, ProductResponse, ProductDB
from database import get_db

router = APIRouter()

# Route to create a new product
@router.post("/", response_model=ProductResponse, status_code=201)
async def create_product(product: Product, db: Session = Depends(get_db)):
    product_db = ProductDB(**product.dict())
    db.add(product_db)
    db.commit()
    db.refresh(product_db)
    return ProductResponse(**product.dict(), id=product_db.id)

# Route to get all products
@router.get("/", response_model=List[ProductResponse])
async def get_products(categoryId: Optional[str] = None, name: Optional[str] = None, db: Session = Depends(get_db)):
    query = db.query(ProductDB)
    if categoryId:
        query = query.filter(ProductDB.categoryId == categoryId)
    if name:
        query = query.filter(ProductDB.name.ilike(f"%{name}%"))
    products = query.all()
    return [ProductResponse(id=p.id, name=p.name, description=p.description, price=p.price, categoryId=p.categoryId) for p in products]

# Route to get a product by ID
@router.get("/{id}", response_model=ProductResponse)
async def get_product(id: int, db: Session = Depends(get_db)):
    product = db.query(ProductDB).filter(ProductDB.id == id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return ProductResponse(id=product.id, name=product.name, description=product.description, price=product.price, categoryId=product.categoryId)

# Route to update a product by ID
@router.put("/{id}", response_model=ProductResponse)
async def update_product(id: int, product: Product, db: Session = Depends(get_db)):
    product_db = db.query(ProductDB).filter(ProductDB.id == id).first()
    if not product_db:
        raise HTTPException(status_code=404, detail="Product not found")
    for key, value in product.dict().items():
        setattr(product_db, key, value)
    db.commit()
    db.refresh(product_db)
    return ProductResponse(id=product_db.id, **product.dict())

# Route to delete a product by ID
@router.delete("/{id}", status_code=200)
async def delete_product(id: int, db: Session = Depends(get_db)):
    product = db.query(ProductDB).filter(ProductDB.id == id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    db.delete(product)
    # Delete associated reviews (including their comments)
    from models import ReviewDB
    db.query(ReviewDB).filter(ReviewDB.productId == id).delete()
    db.commit()
    return {"message": "Product and associated reviews deleted"}