from pydantic import BaseModel, Field, validator
from typing import Optional
from datetime import datetime
from app.models.schedule import ScheduleStatus

class PostScheduleBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    content: str = Field(..., min_length=1)
    scheduled_time: datetime

class PostScheduleCreate(PostScheduleBase):
    @validator('scheduled_time')
    def validate_scheduled_time(cls, v):
        if v <= datetime.now():
            raise ValueError('Scheduled time must be in the future')
        return v

class PostScheduleUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    content: Optional[str] = Field(None, min_length=1)
    scheduled_time: Optional[datetime] = None
    status: Optional[ScheduleStatus] = None
    
    @validator('scheduled_time')
    def validate_scheduled_time(cls, v):
        if v and v <= datetime.now():
            raise ValueError('Scheduled time must be in the future')
        return v

class PostScheduleInDB(PostScheduleBase):
    id: int
    user_id: int
    status: ScheduleStatus
    published_post_id: Optional[int] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

class PostSchedule(PostScheduleInDB):
    user: Optional["User"] = None

# Import to avoid circular imports
from app.schemas.user import User

PostSchedule.model_rebuild()