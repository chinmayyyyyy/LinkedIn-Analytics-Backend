#!/usr/bin/env python3
"""
Script to populate the database with dummy data for testing.
"""

import asyncio
from datetime import datetime, timedelta
from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine
import random
from faker import Faker

from app.core.config import settings
from app.models import Base
from app.models.user import User, UserRole
from app.models.post import Post
from app.models.analytics import PostAnalytics
from app.models.schedule import PostSchedule, ScheduleStatus
from app.core.security import get_password_hash

fake = Faker()

# Create engine and session
engine = create_engine(settings.DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def create_users(db, num_users=10):
    """Create dummy users"""
    users = []
    
    # Create admin user
    admin_user = User(
        email="admin@example.com",
        username="admin",
        hashed_password=get_password_hash("admin123"),
        full_name="System Administrator",
        role=UserRole.ADMIN,
        is_active=True
    )
    users.append(admin_user)
    
    # Create regular users
    for i in range(num_users - 1):
        user = User(
            email=fake.email(),
            username=fake.user_name() + str(i),  # Ensure uniqueness
            hashed_password=get_password_hash("password123"),
            full_name=fake.name(),
            role=UserRole.USER,
            is_active=True
        )
        users.append(user)
    
    db.add_all(users)
    db.commit()
    return users

def create_posts(db, users, num_posts=50):
    """Create dummy posts"""
    posts = []
    
    for i in range(num_posts):
        author = random.choice(users)
        
        # Create posts with varying publish times
        published_at = fake.date_time_between(start_date='-30d', end_date='now')
        
        post = Post(
            title=fake.catch_phrase(),
            content=fake.text(max_nb_chars=500),
            author_id=author.id,
            is_published=True,
            published_at=published_at
        )
        posts.append(post)
    
    db.add_all(posts)
    db.commit()
    return posts

def create_analytics(db, posts):
    """Create analytics for posts"""
    analytics_list = []
    
    for post in posts:
        # Generate realistic analytics data
        likes = random.randint(0, 500)
        praise = random.randint(0, 200)
        empathy = random.randint(0, 100)
        interest = random.randint(0, 300)
        appreciation = random.randint(0, 150)
        
        analytics = PostAnalytics(
            post_id=post.id,
            likes=likes,
            praise=praise,
            empathy=empathy,
            interest=interest,
            appreciation=appreciation,
            total_comments=random.randint(0, 100),
            total_shares=random.randint(0, 50),
            total_impressions=random.randint(100, 5000)
        )
        
        # Calculate total reactions
        analytics.calculate_total_reactions()
        analytics_list.append(analytics)
    
    db.add_all(analytics_list)
    db.commit()
    return analytics_list

def create_scheduled_posts(db, users, num_scheduled=10):
    """Create scheduled posts"""
    scheduled_posts = []
    
    for i in range(num_scheduled):
        author = random.choice(users)
        
        # Create future scheduled times
        scheduled_time = fake.date_time_between(start_date='+1h', end_date='+30d')
        
        status_choices = [ScheduleStatus.SCHEDULED, ScheduleStatus.PUBLISHED, ScheduleStatus.FAILED]
        status = random.choice(status_choices)
        
        scheduled_post = PostSchedule(
            user_id=author.id,
            title=fake.catch_phrase(),
            content=fake.text(max_nb_chars=500),
            scheduled_time=scheduled_time,
            status=status
        )
        scheduled_posts.append(scheduled_post)
    
    db.add_all(scheduled_posts)
    db.commit()
    return scheduled_posts

def populate_database():
    """Main function to populate the database"""
    # Create tables
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    try:
        print("Creating users...")
        users = create_users(db, num_users=10)
        print(f"Created {len(users)} users")
        
        print("Creating posts...")
        posts = create_posts(db, users, num_posts=50)
        print(f"Created {len(posts)} posts")
        
        print("Creating analytics...")
        analytics = create_analytics(db, posts)
        print(f"Created {len(analytics)} analytics records")
        
        print("Creating scheduled posts...")
        scheduled = create_scheduled_posts(db, users, num_scheduled=10)
        print(f"Created {len(scheduled)} scheduled posts")
        
        print("\nDatabase populated successfully!")
        print("\nDefault credentials:")
        print("Admin user - Email: admin@example.com, Username: admin, Password: admin123")
        print("Regular users - Username: various, Password: password123")
        
    except Exception as e:
        print(f"Error populating database: {e}")
        db.rollback()
        raise
    finally:
        db.close()

if __name__ == "__main__":
    populate_database()