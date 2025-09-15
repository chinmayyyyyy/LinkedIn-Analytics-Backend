# LinkedIn Analytics Backend API

A comprehensive FastAPI-based backend system for LinkedIn analytics with post scheduling, user management, and detailed analytics tracking.

## 🚀 Features

- **JWT Authentication** with role-based access control (Admin/User)
- **CRUD Operations** for posts with advanced filtering
- **Post Analytics** with multiple reaction types and engagement metrics
- **Post Scheduling** with background task processing
- **Comprehensive API** with proper error handling and validation
- **Database Design** optimized with indexes for performance
- **Docker Support** for easy deployment
- **Postman Collection** included for API testing

## 📋 Requirements

- Python 3.11+
- PostgreSQL 15+
- Redis 7+
- Docker & Docker Compose (optional)

## 🛠️ Installation

### Local Development

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd Social-Sense-Assignment
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Setup environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your database and Redis configurations
   ```

5. **Setup PostgreSQL database**
   ```sql
   CREATE DATABASE linkedin_analytics;
   ```

6. **Run database migrations**
   ```bash
   alembic upgrade head
   ```

7. **Populate with dummy data** (optional)
   ```bash
   python populate_db.py
   ```

8. **Start the application**
   ```bash
   uvicorn main:app --reload
   ```

### Docker Development

1. **Clone and navigate to the repository**
   ```bash
   git clone <repository-url>
   cd Social-Sense-Assignment
   ```

2. **Run with Docker Compose**
   ```bash
   docker-compose up --build
   ```

The API will be available at `http://localhost:8000`

## 🐳 Production Deployment

### Using Docker Compose

1. **Create production environment file**
   ```bash
   cp .env.example .env.prod
   # Edit .env.prod with production values
   ```

2. **Deploy with production configuration**
   ```bash
   docker-compose -f docker-compose.prod.yml up -d
   ```

### Manual Deployment

1. **Build production image**
   ```bash
   docker build -f Dockerfile.prod -t linkedin-analytics .
   ```

2. **Run with production settings**
   ```bash
   docker run -d -p 80:8000 --env-file .env.prod linkedin-analytics
   ```

## 📊 Database Schema

### Users Table
- `id` (Primary Key)
- `email` (Unique)
- `username` (Unique)
- `hashed_password`
- `full_name`
- `role` (admin/user)
- `is_active`
- `created_at`, `updated_at`

### Posts Table
- `id` (Primary Key)
- `title`
- `content`
- `author_id` (Foreign Key → Users)
- `is_published`
- `published_at`
- `created_at`, `updated_at`

### Post Analytics Table
- `id` (Primary Key)
- `post_id` (Foreign Key → Posts, Unique)
- `likes`, `praise`, `empathy`, `interest`, `appreciation`
- `total_reactions` (calculated)
- `total_comments`, `total_shares`, `total_impressions`
- `created_at`, `updated_at`

### Post Schedules Table
- `id` (Primary Key)
- `user_id` (Foreign Key → Users)
- `title`, `content`
- `scheduled_time`
- `status` (scheduled/published/failed/cancelled)
- `published_post_id` (Foreign Key → Posts)
- `created_at`, `updated_at`

## 🔐 Authentication

The API uses JWT (JSON Web Tokens) for authentication with two roles:

- **Admin**: Full access to all posts and analytics
- **User**: Access only to their own posts and analytics

### Default Credentials (after running populate_db.py)
- **Admin**: username: `admin`, password: `admin123`
- **Users**: password: `password123` for all generated users

## 📚 API Endpoints

### Authentication
- `POST /api/v1/auth/register` - Register new user
- `POST /api/v1/auth/login` - OAuth2 login (form-data)
- `POST /api/v1/auth/login-json` - JSON login
- `GET /api/v1/auth/me` - Get current user

### Users
- `GET /api/v1/users/` - List all users (Admin only)
- `GET /api/v1/users/{user_id}` - Get user by ID
- `PUT /api/v1/users/{user_id}` - Update user
- `DELETE /api/v1/users/{user_id}` - Delete user (Admin only)

### Posts
- `POST /api/v1/posts/` - Create new post
- `GET /api/v1/posts/` - List posts with filters
- `GET /api/v1/posts/{post_id}` - Get post by ID
- `PUT /api/v1/posts/{post_id}` - Update post
- `DELETE /api/v1/posts/{post_id}` - Delete post
- `GET /api/v1/posts/user/{user_id}` - Get posts by user

### Analytics
- `GET /api/v1/analytics/post/{post_id}` - Get post analytics
- `PUT /api/v1/analytics/post/{post_id}` - Update post analytics
- `GET /api/v1/analytics/top-posts` - Get top performing posts
- `GET /api/v1/analytics/insights` - Get analytics insights

### Scheduling
- `POST /api/v1/schedule/` - Schedule a post
- `GET /api/v1/schedule/` - List scheduled posts
- `GET /api/v1/schedule/{schedule_id}` - Get scheduled post
- `PUT /api/v1/schedule/{schedule_id}` - Update scheduled post
- `DELETE /api/v1/schedule/{schedule_id}` - Cancel scheduled post

## 🔄 Post Scheduling System

The post scheduling system uses **Celery** with **Redis** as the message broker:

1. **Scheduling**: Users schedule posts with specific date/time
2. **Processing**: Celery Beat runs every minute to check for due posts
3. **Publishing**: Posts are published within the specified minute
4. **Simulation**: LinkedIn API calls are simulated (placeholder function)

### Celery Components
- **Celery Worker**: Processes scheduled post publishing
- **Celery Beat**: Periodic scheduler that checks for due posts
- **Redis**: Message broker and result backend

## 📋 Testing with Postman

1. **Import the collection**: Import `LinkedIn_Analytics_API.postman_collection.json`
2. **Set environment variables**:
   - `base_url`: `http://localhost:8000`
   - `access_token`: Will be set automatically after login
3. **Authentication flow**:
   - Register a new user or login with existing credentials
   - The access token will be automatically stored
4. **Test the endpoints**: All endpoints include proper authentication

## 🗂️ Project Structure

```
Social-Sense-Assignment/
├── app/
│   ├── api/
│   │   └── api_v1/
│   │       ├── endpoints/
│   │       │   ├── auth.py
│   │       │   ├── users.py
│   │       │   ├── posts.py
│   │       │   ├── analytics.py
│   │       │   └── schedule.py
│   │       └── api.py
│   ├── core/
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── security.py
│   │   ├── deps.py
│   │   ├── exceptions.py
│   │   └── error_handlers.py
│   ├── models/
│   │   ├── user.py
│   │   ├── post.py
│   │   ├── analytics.py
│   │   └── schedule.py
│   ├── schemas/
│   │   ├── user.py
│   │   ├── post.py
│   │   ├── analytics.py
│   │   └── schedule.py
│   └── services/
│       └── scheduler.py
├── alembic/
├── main.py
├── requirements.txt
├── docker-compose.yml
├── docker-compose.prod.yml
├── Dockerfile
├── Dockerfile.prod
├── nginx.conf
├── populate_db.py
└── LinkedIn_Analytics_API.postman_collection.json
```

## 🔧 Configuration

Key configuration options in `.env`:

```env
# Database
DATABASE_URL=postgresql://postgres:password@localhost:5432/linkedin_analytics

# Security
SECRET_KEY=your-super-secret-key
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Redis & Celery
REDIS_URL=redis://localhost:6379/0
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://redis:6379/0
```

## 🚀 Performance Optimizations

- **Database Indexes**: Optimized indexes on frequently queried columns
- **Connection Pooling**: SQLAlchemy connection pooling
- **Caching**: Redis for caching and task queue
- **Async Operations**: FastAPI async support
- **Background Tasks**: Celery for post scheduling

## 🛡️ Security Features

- **JWT Authentication**: Secure token-based authentication
- **Password Hashing**: bcrypt for password security
- **Role-based Access**: Admin and User roles with proper permissions
- **Input Validation**: Pydantic models for request validation
- **CORS Configuration**: Configurable cross-origin requests
- **Rate Limiting**: Nginx rate limiting in production

## 📈 Monitoring & Logging

- **Error Handling**: Comprehensive error handling with proper HTTP status codes
- **Logging**: Structured logging throughout the application
- **Health Checks**: Docker health checks for all services
- **Metrics**: Ready for integration with monitoring tools

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License.

## 📞 Support

For questions or support, please open an issue in the repository.