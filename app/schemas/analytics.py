from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class PostAnalyticsBase(BaseModel):
    likes: int = Field(0, ge=0)
    praise: int = Field(0, ge=0)
    empathy: int = Field(0, ge=0)
    interest: int = Field(0, ge=0)
    appreciation: int = Field(0, ge=0)
    total_comments: int = Field(0, ge=0)
    total_shares: int = Field(0, ge=0)
    total_impressions: int = Field(0, ge=0)

class PostAnalyticsCreate(PostAnalyticsBase):
    post_id: int

class PostAnalyticsUpdate(BaseModel):
    likes: Optional[int] = Field(None, ge=0)
    praise: Optional[int] = Field(None, ge=0)
    empathy: Optional[int] = Field(None, ge=0)
    interest: Optional[int] = Field(None, ge=0)
    appreciation: Optional[int] = Field(None, ge=0)
    total_comments: Optional[int] = Field(None, ge=0)
    total_shares: Optional[int] = Field(None, ge=0)
    total_impressions: Optional[int] = Field(None, ge=0)

class PostAnalyticsInDB(PostAnalyticsBase):
    id: int
    post_id: int
    total_reactions: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

class PostAnalytics(PostAnalyticsInDB):
    total_engagement: int

# Analytics insights
class TopPostAnalytics(BaseModel):
    post_id: int
    title: str
    total_reactions: int
    total_engagement: int
    total_impressions: int
    engagement_rate: float  # total_engagement / total_impressions

class AnalyticsInsights(BaseModel):
    total_posts: int
    total_reactions: int
    total_engagement: int
    total_impressions: int
    avg_engagement_rate: float
    top_posts: list[TopPostAnalytics]