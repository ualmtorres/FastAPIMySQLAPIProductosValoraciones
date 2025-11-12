from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session
from typing import List
from models import UserRequest, UserResponse
from database import get_db

router = APIRouter()

# Route to create a new user
@router.post("/", response_model=UserResponse, status_code=201)
async def create_user(user: UserRequest, db: Session = Depends(get_db)):
    try:
        result = db.execute(text("INSERT INTO users (username, email) VALUES (:username, :email)"), {"username": user.username, "email": user.email})
        db.commit()
        user_id = result.lastrowid
        result_select = db.execute(text("SELECT id, username, email, created_at FROM users WHERE id = :id"), {"id": user_id})
        row = result_select.fetchone()
        return UserResponse(id=row[0], username=row[1], email=row[2], created_at=row[3].strftime("%Y-%m-%dT%H:%M:%SZ"))
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))

# Route to get all users
@router.get("/", response_model=List[UserResponse])
async def get_users(db: Session = Depends(get_db)):
    result = db.execute(text("SELECT id, username, email, created_at FROM users"))
    users = []
    for row in result:
        users.append(UserResponse(id=row[0], username=row[1], email=row[2], created_at=row[3].strftime("%Y-%m-%dT%H:%M:%SZ")))
    return users

# Route to get a user by ID
@router.get("/{id}", response_model=UserResponse)
async def get_user(id: int, db: Session = Depends(get_db)):
    result = db.execute(text("SELECT id, username, email, created_at FROM users WHERE id = :id"), {"id": id})
    row = result.fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="User not found")
    return UserResponse(id=row[0], username=row[1], email=row[2], created_at=row[3].strftime("%Y-%m-%dT%H:%M:%SZ"))

# Route to update a user by ID
@router.put("/{id}", response_model=UserResponse)
async def update_user(id: int, user: UserRequest, db: Session = Depends(get_db)):
    try:
        db.execute(text("UPDATE users SET username = :username, email = :email WHERE id = :id"), {"username": user.username, "email": user.email, "id": id})
        db.commit()
        result = db.execute(text("SELECT id, username, email, created_at FROM users WHERE id = :id"), {"id": id})
        row = result.fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="User not found")
        return UserResponse(id=row[0], username=row[1], email=row[2], created_at=row[3].strftime("%Y-%m-%dT%H:%M:%SZ"))
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))

# Route to delete a user by ID
@router.delete("/{id}")
async def delete_user(id: int, db: Session = Depends(get_db)):
    try:
        result = db.execute(text("DELETE FROM users WHERE id = :id"), {"id": id})
        if result.rowcount == 0:
            raise HTTPException(status_code=404, detail="User not found")
        db.commit()
        return {"message": "User deleted"}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))
