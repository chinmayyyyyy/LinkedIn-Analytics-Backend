from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime

class PostBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    content: str = Field(..., min_length=1)

class PostCreate(PostBase):
    pass

class PostUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    content: Optional[str] = Field(None, min_length=1)
    is_published: Optional[bool] = None

class PostInDB(PostBase):
    id: int
    author_id: int
    is_published: bool
    published_at: datetime
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

class Post(PostInDB):
    author: Optional["User"] = None
    analytics: Optional["PostAnalytics"] = None

# Post filtering
class PostFilter(BaseModel):
    author_id: Optional[int] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    is_published: Optional[bool] = None
    skip: int = Field(0, ge=0)
    limit: int = Field(100, ge=1, le=1000)

# Import to avoid circular imports
from app.schemas.user import User
from app.schemas.analytics import PostAnalytics

Post.model_rebuild()