from typing import Any, List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from datetime import datetime

from app.core.database import get_db
from app.core.deps import get_current_active_user
from app.models.user import User
from app.models.post import Post
from app.models.analytics import PostAnalytics
from app.schemas.post import Post as PostSchema, PostCreate, PostUpdate, PostFilter

router = APIRouter()

@router.post("/", response_model=PostSchema)
def create_post(
    post_create: PostCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """
    Create new post.
    """
    post = Post(
        title=post_create.title,
        content=post_create.content,
        author_id=current_user.id
    )
    db.add(post)
    db.commit()
    db.refresh(post)
    
    # Create initial analytics record
    analytics = PostAnalytics(post_id=post.id)
    db.add(analytics)
    db.commit()
    
    return post

@router.get("/", response_model=List[PostSchema])
def read_posts(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    author_id: Optional[int] = Query(None),
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    is_published: Optional[bool] = Query(None),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """
    Retrieve posts with filtering options.
    Users can only see their own posts unless they're admin.
    """
    query = db.query(Post)
    
    # Role-based filtering
    if current_user.role.value != "admin":
        query = query.filter(Post.author_id == current_user.id)
    elif author_id:
        query = query.filter(Post.author_id == author_id)
    
    # Apply filters
    if start_date:
        query = query.filter(Post.published_at >= start_date)
    if end_date:
        query = query.filter(Post.published_at <= end_date)
    if is_published is not None:
        query = query.filter(Post.is_published == is_published)
    
    # Order by published_at descending
    query = query.order_by(Post.published_at.desc())
    
    posts = query.offset(skip).limit(limit).all()
    return posts

@router.get("/{post_id}", response_model=PostSchema)
def read_post(
    post_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """
    Get post by ID.
    """
    post = db.query(Post).filter(Post.id == post_id).first()
    if not post:
        raise HTTPException(
            status_code=404,
            detail="Post not found"
        )
    
    # Check permissions
    if current_user.role.value != "admin" and post.author_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    return post

@router.put("/{post_id}", response_model=PostSchema)
def update_post(
    post_id: int,
    post_update: PostUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """
    Update post.
    """
    post = db.query(Post).filter(Post.id == post_id).first()
    if not post:
        raise HTTPException(
            status_code=404,
            detail="Post not found"
        )
    
    # Check permissions
    if current_user.role.value != "admin" and post.author_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    # Update fields
    update_data = post_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(post, field, value)
    
    db.add(post)
    db.commit()
    db.refresh(post)
    return post

@router.delete("/{post_id}")
def delete_post(
    post_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """
    Delete post.
    """
    post = db.query(Post).filter(Post.id == post_id).first()
    if not post:
        raise HTTPException(
            status_code=404,
            detail="Post not found"
        )
    
    # Check permissions
    if current_user.role.value != "admin" and post.author_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    db.delete(post)
    db.commit()
    return {"message": "Post deleted successfully"}

@router.get("/user/{user_id}", response_model=List[PostSchema])
def read_user_posts(
    user_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """
    Get posts by specific user.
    Users can only see their own posts unless they're admin.
    """
    # Check permissions
    if current_user.role.value != "admin" and user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    posts = (
        db.query(Post)
        .filter(Post.author_id == user_id)
        .order_by(Post.published_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )
    return posts