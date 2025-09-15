from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Enum as SQLEnum, Index
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base
import enum

class ScheduleStatus(enum.Enum):
    SCHEDULED = "scheduled"
    PUBLISHED = "published"
    FAILED = "failed"
    CANCELLED = "cancelled"

class PostSchedule(Base):
    __tablename__ = "post_schedules"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    title = Column(String, nullable=False)
    content = Column(Text, nullable=False)
    
    # Scheduling details
    scheduled_time = Column(DateTime(timezone=True), nullable=False)
    status = Column(SQLEnum(ScheduleStatus), default=ScheduleStatus.SCHEDULED, nullable=False)
    
    # Published post reference (when scheduled post goes live)
    published_post_id = Column(Integer, ForeignKey("posts.id"), nullable=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    user = relationship("User", back_populates="scheduled_posts")
    published_post = relationship("Post")
    
    # Indexes for optimization (especially for scheduler queries)
    __table_args__ = (
        Index('idx_schedules_time_status', 'scheduled_time', 'status'),
        Index('idx_schedules_status', 'status'),
        Index('idx_schedules_user_time', 'user_id', 'scheduled_time'),
    )