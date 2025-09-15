from typing import Any, List
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from datetime import datetime, timedelta

from app.core.database import get_db
from app.core.deps import get_current_active_user
from app.models.user import User
from app.models.schedule import PostSchedule, ScheduleStatus
from app.schemas.schedule import (
    PostSchedule as PostScheduleSchema,
    PostScheduleCreate,
    PostScheduleUpdate
)

router = APIRouter()

@router.post("/", response_model=PostScheduleSchema)
def schedule_post(
    post_schedule: PostScheduleCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """
    Schedule a new post.
    """
    # Validate scheduling time is in the future
    if post_schedule.scheduled_time <= datetime.utcnow():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Scheduled time must be in the future"
        )
    
    # Create scheduled post
    scheduled_post = PostSchedule(
        user_id=current_user.id,
        title=post_schedule.title,
        content=post_schedule.content,
        scheduled_time=post_schedule.scheduled_time,
        status=ScheduleStatus.SCHEDULED
    )
    
    db.add(scheduled_post)
    db.commit()
    db.refresh(scheduled_post)
    
    return scheduled_post

@router.get("/", response_model=List[PostScheduleSchema])
def get_scheduled_posts(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    status: ScheduleStatus = Query(None),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """
    Get scheduled posts.
    Users can only see their own scheduled posts unless they're admin.
    """
    query = db.query(PostSchedule)
    
    # Role-based filtering
    if current_user.role.value != "admin":
        query = query.filter(PostSchedule.user_id == current_user.id)
    
    # Status filtering
    if status:
        query = query.filter(PostSchedule.status == status)
    
    # Order by scheduled time
    query = query.order_by(PostSchedule.scheduled_time.asc())
    
    scheduled_posts = query.offset(skip).limit(limit).all()
    return scheduled_posts

@router.get("/{schedule_id}", response_model=PostScheduleSchema)
def get_scheduled_post(
    schedule_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """
    Get a specific scheduled post.
    """
    scheduled_post = db.query(PostSchedule).filter(PostSchedule.id == schedule_id).first()
    if not scheduled_post:
        raise HTTPException(
            status_code=404,
            detail="Scheduled post not found"
        )
    
    # Check permissions
    if current_user.role.value != "admin" and scheduled_post.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    return scheduled_post

@router.put("/{schedule_id}", response_model=PostScheduleSchema)
def update_scheduled_post(
    schedule_id: int,
    post_update: PostScheduleUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """
    Update a scheduled post. Only allowed if not yet published.
    """
    scheduled_post = db.query(PostSchedule).filter(PostSchedule.id == schedule_id).first()
    if not scheduled_post:
        raise HTTPException(
            status_code=404,
            detail="Scheduled post not found"
        )
    
    # Check permissions
    if current_user.role.value != "admin" and scheduled_post.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    # Check if post is already published
    if scheduled_post.status == ScheduleStatus.PUBLISHED:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot update published post"
        )
    
    # Validate new scheduled time if provided
    if post_update.scheduled_time and post_update.scheduled_time <= datetime.utcnow():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Scheduled time must be in the future"
        )
    
    # Update fields
    update_data = post_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(scheduled_post, field, value)
    
    db.add(scheduled_post)
    db.commit()
    db.refresh(scheduled_post)
    
    return scheduled_post

@router.delete("/{schedule_id}")
def cancel_scheduled_post(
    schedule_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """
    Cancel a scheduled post. Only allowed if not yet published.
    """
    scheduled_post = db.query(PostSchedule).filter(PostSchedule.id == schedule_id).first()
    if not scheduled_post:
        raise HTTPException(
            status_code=404,
            detail="Scheduled post not found"
        )
    
    # Check permissions
    if current_user.role.value != "admin" and scheduled_post.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    # Check if post is already published
    if scheduled_post.status == ScheduleStatus.PUBLISHED:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot cancel published post"
        )
    
    # Mark as cancelled instead of deleting
    scheduled_post.status = ScheduleStatus.CANCELLED
    db.add(scheduled_post)
    db.commit()
    
    return {"message": "Scheduled post cancelled successfully"}

@router.get("/user/{user_id}", response_model=List[PostScheduleSchema])
def get_user_scheduled_posts(
    user_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """
    Get scheduled posts for a specific user.
    Users can only see their own scheduled posts unless they're admin.
    """
    # Check permissions
    if current_user.role.value != "admin" and user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    scheduled_posts = (
        db.query(PostSchedule)
        .filter(PostSchedule.user_id == user_id)
        .order_by(PostSchedule.scheduled_time.asc())
        .offset(skip)
        .limit(limit)
        .all()
    )
    
    return scheduled_posts