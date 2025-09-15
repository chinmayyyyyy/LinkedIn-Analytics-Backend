from sqlalchemy import Column, Integer, ForeignKey, DateTime, Index
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base

class PostAnalytics(Base):
    __tablename__ = "post_analytics"
    
    id = Column(Integer, primary_key=True, index=True)
    post_id = Column(Integer, ForeignKey("posts.id"), nullable=False, unique=True)
    
    # Reaction types
    likes = Column(Integer, default=0)
    praise = Column(Integer, default=0)
    empathy = Column(Integer, default=0)
    interest = Column(Integer, default=0)
    appreciation = Column(Integer, default=0)
    
    # Engagement metrics
    total_reactions = Column(Integer, default=0)
    total_comments = Column(Integer, default=0)
    total_shares = Column(Integer, default=0)
    total_impressions = Column(Integer, default=0)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    post = relationship("Post", back_populates="analytics")
    
    # Indexes for optimization
    __table_args__ = (
        Index('idx_analytics_post_id', 'post_id'),
        Index('idx_analytics_total_reactions', 'total_reactions'),
        Index('idx_analytics_total_impressions', 'total_impressions'),
    )
    
    @property
    def total_engagement(self):
        """Calculate total engagement"""
        return self.total_reactions + self.total_comments + self.total_shares
    
    def calculate_total_reactions(self):
        """Calculate and update total reactions"""
        self.total_reactions = (
            self.likes + self.praise + self.empathy + 
            self.interest + self.appreciation
        )
        return self.total_reactions