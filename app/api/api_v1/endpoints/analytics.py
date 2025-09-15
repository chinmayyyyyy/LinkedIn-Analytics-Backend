from typing import Any, List
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, desc, case

from app.core.database import get_db
from app.core.deps import get_current_active_user
from app.models.user import User
from app.models.post import Post
from app.models.analytics import PostAnalytics
from app.schemas.analytics import (
    PostAnalytics as PostAnalyticsSchema,
    PostAnalyticsUpdate,
    TopPostAnalytics,
    AnalyticsInsights
)

router = APIRouter()

@router.get("/post/{post_id}", response_model=PostAnalyticsSchema)
def get_post_analytics(
    post_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """
    Get analytics for a specific post.
    """
    # Get post and check permissions
    post = db.query(Post).filter(Post.id == post_id).first()
    if not post:
        raise HTTPException(
            status_code=404,
            detail="Post not found"
        )
    
    if current_user.role.value != "admin" and post.author_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    analytics = db.query(PostAnalytics).filter(PostAnalytics.post_id == post_id).first()
    if not analytics:
        # Create analytics if not exists
        analytics = PostAnalytics(post_id=post_id)
        db.add(analytics)
        db.commit()
        db.refresh(analytics)
    
    return analytics

@router.put("/post/{post_id}", response_model=PostAnalyticsSchema)
def update_post_analytics(
    post_id: int,
    analytics_update: PostAnalyticsUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """
    Update analytics for a specific post.
    """
    # Get post and check permissions
    post = db.query(Post).filter(Post.id == post_id).first()
    if not post:
        raise HTTPException(
            status_code=404,
            detail="Post not found"
        )
    
    if current_user.role.value != "admin" and post.author_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    analytics = db.query(PostAnalytics).filter(PostAnalytics.post_id == post_id).first()
    if not analytics:
        analytics = PostAnalytics(post_id=post_id)
        db.add(analytics)
    
    # Update fields
    update_data = analytics_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(analytics, field, value)
    
    # Recalculate total reactions
    analytics.calculate_total_reactions()
    
    db.add(analytics)
    db.commit()
    db.refresh(analytics)
    return analytics

@router.get("/top-posts", response_model=List[TopPostAnalytics])
def get_top_posts(
    limit: int = Query(5, ge=1, le=50),
    metric: str = Query("engagement", regex="^(engagement|reactions|impressions)$"),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """
    Get top performing posts by different metrics.
    """
    # Build query
    query = (
        db.query(
            Post.id.label("post_id"),
            Post.title,
            PostAnalytics.total_reactions,
            (PostAnalytics.total_reactions + PostAnalytics.total_comments + PostAnalytics.total_shares).label("total_engagement"),
            PostAnalytics.total_impressions,
            case(
                (PostAnalytics.total_impressions > 0,
                 (PostAnalytics.total_reactions + PostAnalytics.total_comments + PostAnalytics.total_shares) * 100.0 / PostAnalytics.total_impressions),
                else_=0
            ).label("engagement_rate")
        )
        .join(PostAnalytics, Post.id == PostAnalytics.post_id)
        .filter(Post.is_published == True)
    )
    
    # Role-based filtering
    if current_user.role.value != "admin":
        query = query.filter(Post.author_id == current_user.id)
    
    # Order by selected metric
    if metric == "reactions":
        query = query.order_by(desc(PostAnalytics.total_reactions))
    elif metric == "impressions":
        query = query.order_by(desc(PostAnalytics.total_impressions))
    else:  # engagement
        query = query.order_by(desc("total_engagement"))
    
    results = query.limit(limit).all()
    
    return [
        TopPostAnalytics(
            post_id=row.post_id,
            title=row.title,
            total_reactions=row.total_reactions,
            total_engagement=row.total_engagement,
            total_impressions=row.total_impressions,
            engagement_rate=row.engagement_rate
        )
        for row in results
    ]

@router.get("/insights", response_model=AnalyticsInsights)
def get_analytics_insights(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """
    Get comprehensive analytics insights.
    """
    # Base query
    base_query = db.query(Post).join(PostAnalytics, Post.id == PostAnalytics.post_id)
    
    # Role-based filtering
    if current_user.role.value != "admin":
        base_query = base_query.filter(Post.author_id == current_user.id)
    
    # Get aggregated metrics
    stats = (
        base_query
        .with_entities(
            func.count(Post.id).label("total_posts"),
            func.sum(PostAnalytics.total_reactions).label("total_reactions"),
            func.sum(PostAnalytics.total_reactions + PostAnalytics.total_comments + PostAnalytics.total_shares).label("total_engagement"),
            func.sum(PostAnalytics.total_impressions).label("total_impressions"),
            func.avg(
                case(
                    (PostAnalytics.total_impressions > 0,
                     (PostAnalytics.total_reactions + PostAnalytics.total_comments + PostAnalytics.total_shares) * 100.0 / PostAnalytics.total_impressions),
                    else_=0
                )
            ).label("avg_engagement_rate")
        )
        .first()
    )
    
    # Get top 5 posts by engagement
    top_posts_query = (
        base_query
        .with_entities(
            Post.id.label("post_id"),
            Post.title,
            PostAnalytics.total_reactions,
            (PostAnalytics.total_reactions + PostAnalytics.total_comments + PostAnalytics.total_shares).label("total_engagement"),
            PostAnalytics.total_impressions,
            case(
                (PostAnalytics.total_impressions > 0,
                 (PostAnalytics.total_reactions + PostAnalytics.total_comments + PostAnalytics.total_shares) * 100.0 / PostAnalytics.total_impressions),
                else_=0
            ).label("engagement_rate")
        )
        .order_by(desc("total_engagement"))
        .limit(5)
        .all()
    )
    
    top_posts = [
        TopPostAnalytics(
            post_id=row.post_id,
            title=row.title,
            total_reactions=row.total_reactions,
            total_engagement=row.total_engagement,
            total_impressions=row.total_impressions,
            engagement_rate=row.engagement_rate
        )
        for row in top_posts_query
    ]
    
    return AnalyticsInsights(
        total_posts=stats.total_posts or 0,
        total_reactions=stats.total_reactions or 0,
        total_engagement=stats.total_engagement or 0,
        total_impressions=stats.total_impressions or 0,
        avg_engagement_rate=float(stats.avg_engagement_rate or 0),
        top_posts=top_posts
    )