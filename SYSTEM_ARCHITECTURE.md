# LinkedIn Analytics Backend - System Architecture

## 📋 Table of Contents
- [System Overview](#system-overview)
- [Architecture Diagram](#architecture-diagram)
- [Core Components](#core-components)
- [Database Design](#database-design)
- [API Architecture](#api-architecture)
- [Authentication & Authorization](#authentication--authorization)
- [Scheduling System](#scheduling-system)
- [Deployment Architecture](#deployment-architecture)
- [Microservices Breakdown](#microservices-breakdown)
- [Data Flow](#data-flow)
- [Scalability Considerations](#scalability-considerations)
- [Security Architecture](#security-architecture)

## 🏗️ System Overview

The LinkedIn Analytics Backend is a microservices-based system designed to handle social media analytics, post management, and automated post scheduling. The system follows a clean architecture pattern with clear separation of concerns.

### Key Features
- **User Management**: Multi-role user system with JWT authentication
- **Post Management**: CRUD operations with advanced filtering
- **Analytics Engine**: Real-time analytics calculation and insights
- **Scheduling System**: Automated post publishing with background processing
- **API Gateway**: RESTful API with comprehensive error handling

## 🎯 Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                           CLIENT LAYER                         │
├─────────────────────────────────────────────────────────────────┤
│  Web Apps  │  Mobile Apps  │  Third-party  │    Postman       │
│            │               │   Clients     │    Testing       │
└─────────────────────────────────────────────────────────────────┘
                                   │
                                   ▼
┌─────────────────────────────────────────────────────────────────┐
│                       APPLICATION LAYER                        │
├─────────────────────────────────────────────────────────────────┤
│                        FastAPI Backend                         │
│  ┌─────────────────┐ ┌─────────────────┐ ┌─────────────────┐  │
│  │   Auth Service  │ │  Posts Service  │ │Analytics Service│  │
│  └─────────────────┘ └─────────────────┘ └─────────────────┘  │
│  ┌─────────────────┐ ┌─────────────────┐ ┌─────────────────┐  │
│  │  User Service   │ │Schedule Service │ │ Validation Layer│  │
│  └─────────────────┘ └─────────────────┘ └─────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
                                   │
                                   ▼
┌─────────────────────────────────────────────────────────────────┐
│                      BACKGROUND PROCESSING                     │
├─────────────────────────────────────────────────────────────────┤
│  ┌─────────────────┐ ┌─────────────────┐ ┌─────────────────┐  │
│  │ Celery Worker   │ │  Celery Beat    │ │   Redis Broker  │  │
│  │ (Post Publisher)│ │  (Scheduler)    │ │  (Message Queue)│  │
│  └─────────────────┘ └─────────────────┘ └─────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
                                   │
                                   ▼
┌─────────────────────────────────────────────────────────────────┐
│                         DATA LAYER                             │
├─────────────────────────────────────────────────────────────────┤
│  ┌─────────────────┐ ┌─────────────────┐ ┌─────────────────┐  │
│  │   PostgreSQL    │ │      Redis      │ │   File Storage  │  │
│  │ (Primary Store) │ │     (Cache)     │ │    (Logs)       │  │
│  └─────────────────┘ └─────────────────┘ └─────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
```

## 🔧 Core Components

### 1. **FastAPI Application Server**
- **Purpose**: Main API server handling HTTP requests
- **Technology**: FastAPI with Uvicorn/Gunicorn
- **Responsibilities**:
  - Request routing and validation
  - Authentication and authorization
  - Business logic execution
  - Response formatting

### 2. **PostgreSQL Database**
- **Purpose**: Primary data storage
- **Technology**: PostgreSQL 15+
- **Responsibilities**:
  - User data storage
  - Posts and analytics storage
  - Scheduled posts management
  - Transactional integrity

### 3. **Redis Cache & Message Broker**
- **Purpose**: Caching and task queue management
- **Technology**: Redis 7+
- **Responsibilities**:
  - Session caching
  - Celery message brokering
  - Rate limiting data
  - Temporary data storage

### 4. **Celery Task Queue**
- **Purpose**: Background task processing
- **Technology**: Celery with Redis backend
- **Components**:
  - **Celery Worker**: Processes scheduled post publishing
  - **Celery Beat**: Periodic task scheduler
  - **Celery Flower**: Task monitoring (optional)

## 🗄️ Database Design

### Entity Relationship Diagram

```
┌─────────────────┐    1:N    ┌─────────────────┐
│      Users      │◄──────────┤      Posts      │
├─────────────────┤           ├─────────────────┤
│ id (PK)         │           │ id (PK)         │
│ email (UNIQUE)  │           │ title           │
│ username (UNQ)  │           │ content         │
│ hashed_password │           │ author_id (FK)  │
│ full_name       │           │ is_published    │
│ role (ENUM)     │           │ published_at    │
│ is_active       │           │ created_at      │
│ created_at      │           │ updated_at      │
│ updated_at      │           └─────────────────┘
└─────────────────┘                    │ 1:1
                                       ▼
┌─────────────────┐           ┌─────────────────┐
│  PostSchedules  │           │  PostAnalytics  │
├─────────────────┤           ├─────────────────┤
│ id (PK)         │           │ id (PK)         │
│ user_id (FK)    │           │ post_id (FK)    │
│ title           │           │ likes           │
│ content         │           │ praise          │
│ scheduled_time  │           │ empathy         │
│ status (ENUM)   │           │ interest        │
│ published_post_id│          │ appreciation    │
│ created_at      │           │ total_reactions │
│ updated_at      │           │ total_comments  │
└─────────────────┘           │ total_shares    │
        │ N:1                 │ total_impressions│
        ▼                     │ created_at      │
┌─────────────────┐           │ updated_at      │
│      Users      │           └─────────────────┘
└─────────────────┘
```

### Database Indexes

```sql
-- Performance-critical indexes
CREATE INDEX idx_posts_author_published ON posts(author_id, published_at);
CREATE INDEX idx_posts_published_at ON posts(published_at);
CREATE INDEX idx_analytics_total_reactions ON post_analytics(total_reactions);
CREATE INDEX idx_schedules_time_status ON post_schedules(scheduled_time, status);
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_username ON users(username);
```

## 🌐 API Architecture

### RESTful API Structure

```
/api/v1/
├── auth/
│   ├── POST /register          # User registration
│   ├── POST /login             # OAuth2 login
│   ├── POST /login-json        # JSON login
│   └── GET  /me               # Current user info
├── users/
│   ├── GET    /               # List users (Admin)
│   ├── GET    /{user_id}      # Get user
│   ├── PUT    /{user_id}      # Update user
│   └── DELETE /{user_id}      # Delete user (Admin)
├── posts/
│   ├── GET    /               # List posts (with filters)
│   ├── POST   /               # Create post
│   ├── GET    /{post_id}      # Get post
│   ├── PUT    /{post_id}      # Update post
│   ├── DELETE /{post_id}      # Delete post
│   └── GET    /user/{user_id} # User's posts
├── analytics/
│   ├── GET /post/{post_id}    # Post analytics
│   ├── PUT /post/{post_id}    # Update analytics
│   ├── GET /top-posts         # Top performing posts
│   └── GET /insights          # Analytics insights
└── schedule/
    ├── GET    /               # List scheduled posts
    ├── POST   /               # Schedule post
    ├── GET    /{schedule_id}  # Get scheduled post
    ├── PUT    /{schedule_id}  # Update scheduled post
    ├── DELETE /{schedule_id}  # Cancel scheduled post
    └── GET    /user/{user_id} # User's scheduled posts
```

### Request/Response Flow

```
┌─────────────┐    HTTP Request    ┌─────────────┐
│   Client    │ ──────────────────► │    Nginx    │
└─────────────┘                    └─────────────┘
                                          │
                                          ▼
┌─────────────┐    Forwarded      ┌─────────────┐
│   FastAPI   │ ◄─────────────────┤  Rate Limit │
│  Middleware │                   │   & Proxy   │
└─────────────┘                   └─────────────┘
        │
        ▼
┌─────────────┐    JWT Verify     ┌─────────────┐
│   Auth      │ ──────────────────► │   Security  │
│ Dependency  │                    │   Module    │
└─────────────┘                    └─────────────┘
        │
        ▼
┌─────────────┐   Validation      ┌─────────────┐
│  Pydantic   │ ──────────────────► │  Business   │
│   Models    │                    │    Logic    │
└─────────────┘                    └─────────────┘
        │
        ▼
┌─────────────┐   DB Operations   ┌─────────────┐
│  Database   │ ◄─────────────────┤ SQLAlchemy  │
│ PostgreSQL  │                   │     ORM     │
└─────────────┘                   └─────────────┘
```

## 🔐 Authentication & Authorization

### JWT Token Flow

```
┌─────────────┐    1. Login       ┌─────────────┐
│   Client    │ ──────────────────► │   Auth API  │
└─────────────┘                    └─────────────┘
        ▲                                 │
        │ 4. JWT Token                    │ 2. Verify
        │    + User Info                  ▼
        │                          ┌─────────────┐
        │                          │  Database   │
        │                          │  (Users)    │
        │                          └─────────────┘
        │                                 │
        │ 3. Generate JWT                 │
        │    (if valid)                   ▼
┌─────────────┐ ◄──────────────────┌─────────────┐
│ JWT Service │                    │  Password   │
│   (Jose)    │                    │ Verification│
└─────────────┘                    └─────────────┘
```

### Role-Based Access Control

```python
# Permission Matrix
┌─────────────────┬─────────┬─────────┐
│ Resource        │  Admin  │  User   │
├─────────────────┼─────────┼─────────┤
│ All Users       │   ✓     │   ✗     │
│ Own Profile     │   ✓     │   ✓     │
│ All Posts       │   ✓     │   ✗     │
│ Own Posts       │   ✓     │   ✓     │
│ All Analytics   │   ✓     │   ✗     │
│ Own Analytics   │   ✓     │   ✓     │
│ All Schedules   │   ✓     │   ✗     │
│ Own Schedules   │   ✓     │   ✓     │
│ System Settings │   ✓     │   ✗     │
└─────────────────┴─────────┴─────────┘
```

## ⏰ Scheduling System

### Post Scheduling Architecture

```
┌─────────────────┐    Schedule     ┌─────────────────┐
│   User Request  │ ───────────────► │   FastAPI API   │
│ (POST /schedule)│                  │   (Validation)  │
└─────────────────┘                  └─────────────────┘
                                             │
                                             ▼
┌─────────────────┐   Store Schedule ┌─────────────────┐
│   PostgreSQL    │ ◄───────────────  │  Schedule DB    │
│ (post_schedules)│                   │    Record       │
└─────────────────┘                   └─────────────────┘
        ▲                                     
        │ Check Every Minute                  
        │                                     
┌─────────────────┐   Celery Beat    ┌─────────────────┐
│ Periodic Checker│ ───────────────► │   Due Posts     │
│  (Every 60s)    │                  │   Finder        │
└─────────────────┘                  └─────────────────┘
        │                                     │
        │ Queue Tasks                         │
        ▼                                     ▼
┌─────────────────┐   Redis Queue   ┌─────────────────┐
│   Redis Broker  │ ◄───────────────  │  Celery Task    │
│  (Task Queue)   │                   │   Creation      │
└─────────────────┘                   └─────────────────┘
        │                                     
        │ Process Tasks                       
        ▼                                     
┌─────────────────┐   Publish Post  ┌─────────────────┐
│ Celery Worker   │ ───────────────► │  LinkedIn API   │
│ (Background)    │                  │  (Simulated)    │
└─────────────────┘                  └─────────────────┘
        │                                     
        │ Update Status                       
        ▼                                     
┌─────────────────┐   Create Post   ┌─────────────────┐
│   PostgreSQL    │ ◄───────────────  │   Post & Ana    │
│  (posts table)  │                   │   Creation      │
└─────────────────┘                   └─────────────────┘
```

### Scheduling Flow Details

1. **Scheduling Phase**:
   - User submits scheduled post via API
   - Validation ensures future scheduling time
   - Record stored in `post_schedules` table with `SCHEDULED` status

2. **Monitoring Phase**:
   - Celery Beat runs every 60 seconds
   - Queries for posts due in current minute
   - Creates individual Celery tasks for each due post

3. **Publishing Phase**:
   - Celery Worker picks up publishing task
   - Simulates LinkedIn API call
   - Creates actual post record on success
   - Updates schedule status to `PUBLISHED`

4. **Error Handling**:
   - Retry mechanism for failed API calls
   - Status tracking (`SCHEDULED`, `PUBLISHED`, `FAILED`, `CANCELLED`)
   - Detailed logging for debugging

## 🚀 Deployment Architecture

### Container Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        DOCKER COMPOSE                          │
├─────────────────────────────────────────────────────────────────┤
│  ┌─────────────┐ ┌─────────────┐ ┌─────────────┐ ┌──────────┐  │
│  │    Nginx    │ │   FastAPI   │ │   Celery    │ │   Celery │  │
│  │  (Proxy)    │ │   (Web)     │ │  (Worker)   │ │  (Beat)  │  │
│  └─────────────┘ └─────────────┘ └─────────────┘ └──────────┘  │
│  ┌─────────────┐ ┌─────────────┐                               │
│  │ PostgreSQL  │ │    Redis    │                               │
│  │    (DB)     │ │   (Cache)   │                               │
│  └─────────────┘ └─────────────┘                               │
└─────────────────────────────────────────────────────────────────┘
```

### Production Deployment Options

#### Option 1: Single Server Deployment
```
┌─────────────────────────────────────────────────────────────────┐
│                      SINGLE SERVER                             │
├─────────────────────────────────────────────────────────────────┤
│  Docker Compose with:                                           │
│  - Nginx (Port 80/443)                                         │
│  - FastAPI App (Multiple Workers)                              │
│  - PostgreSQL (Data Volume)                                    │
│  - Redis (Cache)                                               │
│  - Celery Worker & Beat                                        │
└─────────────────────────────────────────────────────────────────┘
```

#### Option 2: Microservices Deployment
```
┌─────────────────┐ ┌─────────────────┐ ┌─────────────────┐
│   Load Balancer │ │   API Gateway   │ │  Background     │
│   (Nginx/HAProxy│ │   (FastAPI)     │ │  Services       │
│   or Cloud LB)  │ │                 │ │  (Celery)       │
└─────────────────┘ └─────────────────┘ └─────────────────┘
         │                   │                   │
         └─────────────────────────────────────────┘
                           │
         ┌─────────────────────────────────────────┐
         │          SHARED SERVICES                │
         ├─────────────────┬─────────────────┬─────┴──────────┐
         │   PostgreSQL    │      Redis      │   File Storage │
         │   (Primary DB)  │   (Cache/Queue) │   (Optional)   │
         └─────────────────┴─────────────────┴────────────────┘
```

#### Option 3: Cloud-Native Deployment (AWS/Azure/GCP)
```
┌─────────────────────────────────────────────────────────────────┐
│                      CLOUD DEPLOYMENT                          │
├─────────────────────────────────────────────────────────────────┤
│  ┌─────────────┐ ┌─────────────┐ ┌─────────────┐ ┌──────────┐  │
│  │     ALB     │ │     ECS     │ │    RDS      │ │ElastiCache│  │
│  │  (Load Bal) │ │  (FastAPI)  │ │(PostgreSQL) │ │  (Redis) │  │
│  └─────────────┘ └─────────────┘ └─────────────┘ └──────────┘  │
│  ┌─────────────┐ ┌─────────────┐                               │
│  │    ECS      │ │     SQS     │                               │
│  │  (Celery)   │ │ (Alt Queue) │                               │
│  └─────────────┘ └─────────────┘                               │
└─────────────────────────────────────────────────────────────────┘
```

## 🔄 Data Flow

### User Registration & Authentication Flow
```
1. POST /auth/register
   ├── Input Validation (Pydantic)
   ├── Check User Existence (Database)
   ├── Hash Password (bcrypt)
   ├── Store User Record (PostgreSQL)
   └── Return User Object

2. POST /auth/login
   ├── Validate Credentials (Database)
   ├── Verify Password (bcrypt)
   ├── Generate JWT Token (Jose)
   └── Return Token & User Info
```

### Post Creation & Analytics Flow
```
1. POST /posts/
   ├── JWT Authentication
   ├── Input Validation
   ├── Create Post Record
   ├── Create Analytics Record
   └── Return Post Object

2. PUT /analytics/post/{id}
   ├── JWT Authentication
   ├── Permission Check
   ├── Update Analytics
   ├── Recalculate Totals
   └── Return Updated Analytics
```

### Post Scheduling Flow
```
1. POST /schedule/
   ├── JWT Authentication
   ├── Validate Future Time
   ├── Store Schedule Record
   └── Return Schedule Object

2. Celery Beat (Every Minute)
   ├── Query Due Posts
   ├── Create Worker Tasks
   └── Update Processing Status

3. Celery Worker
   ├── Simulate LinkedIn API
   ├── Create Post Record
   ├── Update Schedule Status
   └── Create Analytics Record
```

## 📈 Scalability Considerations

### Horizontal Scaling Points

1. **API Layer Scaling**:
   ```
   - Multiple FastAPI instances behind load balancer
   - Stateless application design
   - Database connection pooling
   - Redis for session storage
   ```

2. **Background Processing Scaling**:
   ```
   - Multiple Celery workers
   - Task partitioning by type
   - Queue prioritization
   - Worker auto-scaling based on queue length
   ```

3. **Database Scaling**:
   ```
   - Read replicas for analytics queries
   - Connection pooling (PgBouncer)
   - Database partitioning for large tables
   - Caching frequently accessed data
   ```

4. **Cache Layer Scaling**:
   ```
   - Redis Cluster for high availability
   - Cache warming strategies
   - TTL optimization
   - Cache invalidation patterns
   ```

### Performance Optimizations

```python
# Database Optimizations
- Proper indexing strategy
- Query optimization with EXPLAIN
- Connection pooling
- Prepared statements

# Application Optimizations  
- Async/await patterns
- Background task processing
- Response caching
- Input validation optimization

# Infrastructure Optimizations
- CDN for static content
- Gzip compression
- HTTP/2 support
- Database query caching
```

## 🛡️ Security Architecture

### Security Layers

```
┌─────────────────────────────────────────────────────────────────┐
│                      SECURITY LAYERS                           │
├─────────────────────────────────────────────────────────────────┤
│  1. Network Security                                            │
│     ├── SSL/TLS Encryption                                      │
│     ├── Firewall Rules                                          │
│     └── Rate Limiting                                           │
│                                                                 │
│  2. Application Security                                        │
│     ├── JWT Authentication                                      │
│     ├── Role-Based Access Control                              │
│     ├── Input Validation                                        │
│     └── SQL Injection Prevention                               │
│                                                                 │
│  3. Data Security                                               │
│     ├── Password Hashing (bcrypt)                              │
│     ├── Database Encryption                                     │
│     ├── Audit Logging                                          │
│     └── Data Validation                                        │
│                                                                 │
│  4. Infrastructure Security                                     │
│     ├── Container Security                                      │
│     ├── Secrets Management                                      │
│     ├── Regular Updates                                         │
│     └── Monitoring & Alerting                                  │
└─────────────────────────────────────────────────────────────────┘
```

### Security Best Practices Implemented

1. **Authentication Security**:
   - JWT tokens with expiration
   - Secure password hashing with bcrypt
   - Token blacklisting capability
   - Rate limiting on auth endpoints

2. **Authorization Security**:
   - Role-based access control
   - Resource ownership validation
   - Endpoint-level permission checks
   - Admin privilege separation

3. **Input Security**:
   - Pydantic model validation
   - SQL injection prevention via ORM
   - XSS prevention in responses
   - File upload restrictions

4. **Infrastructure Security**:
   - Environment variable secrets
   - Docker security best practices
   - Regular dependency updates
   - Security headers in Nginx

## 📊 Monitoring & Observability

### Logging Strategy
```python
# Application Logs
- Request/Response logging
- Error tracking with stack traces
- Performance metrics
- Security event logging

# Infrastructure Logs
- Container health checks
- Database performance logs
- Redis operation logs
- Nginx access/error logs
```

### Health Checks
```python
# API Health Check
GET /health
├── Database connectivity
├── Redis connectivity
├── Celery worker status
└── Overall system status

# Container Health Checks
- FastAPI: HTTP health endpoint
- PostgreSQL: pg_isready command
- Redis: ping command
- Celery: worker heartbeat
```

This architecture provides a robust, scalable, and secure foundation for the LinkedIn Analytics Backend system, with clear separation of concerns and multiple deployment options to suit different requirements and scales.
