from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from models import Review, ReviewResponse, ReviewDB
from database import get_db
import pytz

router = APIRouter()

# Route to create a new review
@router.post("/", response_model=ReviewResponse, status_code=201)
async def create_review(review: Review, db: Session = Depends(get_db)):
    review_db = ReviewDB(**review.dict(), createdAt=datetime.now(pytz.UTC))
    db.add(review_db)
    db.commit()
    db.refresh(review_db)
    return ReviewResponse(id=review_db.id, createdAt=review_db.createdAt.strftime("%Y-%m-%dT%H:%M:%SZ"), **review.dict())

# Route to get all reviews or filter by productId or userId
@router.get("/", response_model=List[ReviewResponse])
async def get_reviews(productId: Optional[int] = None, userId: Optional[str] = None, db: Session = Depends(get_db)):
    query = db.query(ReviewDB)
    if productId:
        query = query.filter(ReviewDB.productId == productId)
    if userId:
        query = query.filter(ReviewDB.userId == userId)
    reviews = query.all()
    return [ReviewResponse(id=r.id, productId=r.productId, userId=r.userId, username=r.username, rating=r.rating, comment=r.comment, createdAt=r.createdAt.strftime("%Y-%m-%dT%H:%M:%SZ"), updatedAt=r.updatedAt.strftime("%Y-%m-%dT%H:%M:%SZ") if r.updatedAt else None) for r in reviews]

# Route to update a review by ID
@router.put("/{id}", response_model=ReviewResponse)
async def update_review(id: int, review: Review, db: Session = Depends(get_db)):
    review_db = db.query(ReviewDB).filter(ReviewDB.id == id, ReviewDB.userId == review.userId).first()
    if not review_db:
        raise HTTPException(status_code=403, detail="You can only update your own reviews")
    review_db.rating = review.rating
    review_db.comment = review.comment
    review_db.updatedAt = datetime.now(pytz.UTC)
    db.commit()
    db.refresh(review_db)
    return ReviewResponse(id=review_db.id, productId=review_db.productId, userId=review_db.userId, username=review_db.username, rating=review_db.rating, comment=review_db.comment, createdAt=review_db.createdAt.strftime("%Y-%m-%dT%H:%M:%SZ"), updatedAt=review_db.updatedAt.strftime("%Y-%m-%dT%H:%M:%SZ"))

# Route to delete a review by ID
@router.delete("/{id}")
async def delete_review(id: int, request_body: dict, db: Session = Depends(get_db)):
    userId = request_body.get("userId")
    if not userId:
        raise HTTPException(status_code=400, detail="userId is required in request body")
    review = db.query(ReviewDB).filter(ReviewDB.id == id, ReviewDB.userId == userId).first()
    if not review:
        raise HTTPException(status_code=403, detail="You can only delete your own reviews")
    db.delete(review)
    db.commit()
    return {"message": "Review deleted"}
