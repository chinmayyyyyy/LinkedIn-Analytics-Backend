from celery import Celery
from datetime import datetime, timedelta
from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine
import logging

from app.core.config import settings
from app.models.schedule import PostSchedule, ScheduleStatus
from app.models.post import Post
from app.models.analytics import PostAnalytics

# Create separate engine for Celery tasks
engine = create_engine(settings.DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

celery_app = Celery(
    "linkedin_analytics",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND
)

logger = logging.getLogger(__name__)

def simulate_linkedin_api_post(title: str, content: str) -> bool:
    """
    Simulate LinkedIn API post request.
    In a real implementation, this would make an actual API call to LinkedIn.
    """
    logger.info(f"Simulating LinkedIn API post: {title}")
    # Simulate API processing time
    import time
    time.sleep(1)
    
    # Simulate success (you could add failure scenarios here)
    return True

@celery_app.task(bind=True, max_retries=3)
def publish_scheduled_post(self, schedule_id: int):
    """
    Celery task to publish a scheduled post.
    """
    db = SessionLocal()
    try:
        # Get the scheduled post
        scheduled_post = db.query(PostSchedule).filter(
            PostSchedule.id == schedule_id,
            PostSchedule.status == ScheduleStatus.SCHEDULED
        ).first()
        
        if not scheduled_post:
            logger.warning(f"Scheduled post {schedule_id} not found or already processed")
            return
        
        # Check if it's time to publish (within the minute)
        now = datetime.utcnow()
        if now < scheduled_post.scheduled_time or now > scheduled_post.scheduled_time + timedelta(minutes=1):
            logger.warning(f"Post {schedule_id} scheduling time mismatch")
            return
        
        try:
            # Simulate LinkedIn API call
            success = simulate_linkedin_api_post(
                scheduled_post.title, 
                scheduled_post.content
            )
            
            if success:
                # Create the actual post
                new_post = Post(
                    title=scheduled_post.title,
                    content=scheduled_post.content,
                    author_id=scheduled_post.user_id,
                    is_published=True,
                    published_at=now
                )
                db.add(new_post)
                db.flush()  # Get the ID
                
                # Create analytics record
                analytics = PostAnalytics(post_id=new_post.id)
                db.add(analytics)
                
                # Update scheduled post status
                scheduled_post.status = ScheduleStatus.PUBLISHED
                scheduled_post.published_post_id = new_post.id
                
                db.commit()
                logger.info(f"Successfully published scheduled post {schedule_id} as post {new_post.id}")
                
            else:
                # Mark as failed
                scheduled_post.status = ScheduleStatus.FAILED
                db.commit()
                logger.error(f"Failed to publish scheduled post {schedule_id}")
                
        except Exception as e:
            # Mark as failed and retry
            scheduled_post.status = ScheduleStatus.FAILED
            db.commit()
            logger.error(f"Error publishing scheduled post {schedule_id}: {str(e)}")
            
            # Retry the task
            raise self.retry(countdown=60 * (2 ** self.request.retries))
            
    except Exception as e:
        logger.error(f"Critical error in publish_scheduled_post {schedule_id}: {str(e)}")
        db.rollback()
        raise
    finally:
        db.close()

@celery_app.task
def process_scheduled_posts():
    """
    Periodic task to check and queue scheduled posts for publishing.
    This should be run every minute.
    """
    db = SessionLocal()
    try:
        now = datetime.utcnow()
        # Find posts that should be published in the next minute
        upcoming_posts = db.query(PostSchedule).filter(
            PostSchedule.status == ScheduleStatus.SCHEDULED,
            PostSchedule.scheduled_time <= now,
            PostSchedule.scheduled_time > now - timedelta(minutes=1)
        ).all()
        
        for scheduled_post in upcoming_posts:
            # Calculate delay to publish at the exact scheduled time
            delay = (scheduled_post.scheduled_time - now).total_seconds()
            if delay < 0:
                delay = 0
            
            # Queue the publishing task
            publish_scheduled_post.apply_async(
                args=[scheduled_post.id],
                countdown=delay
            )
            logger.info(f"Queued scheduled post {scheduled_post.id} for publishing in {delay} seconds")
            
    except Exception as e:
        logger.error(f"Error in process_scheduled_posts: {str(e)}")
    finally:
        db.close()

# Configure periodic tasks
celery_app.conf.beat_schedule = {
    'process-scheduled-posts': {
        'task': 'app.services.scheduler.process_scheduled_posts',
        'schedule': 60.0,  # Run every minute
    },
}
celery_app.conf.timezone = 'UTC'