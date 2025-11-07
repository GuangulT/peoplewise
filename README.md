# PeopleWise HR Management System

A comprehensive HR management system with React frontend and FastAPI backend.

## 🚀 Quick Start with Docker

### Prerequisites
- Docker Desktop installed and running
- Git

### Setup Instructions

1. **Clone the repository**
   ```bash
   git clone https://github.com/alixhypher/Endless-Moments-HR.git
   cd PeopleWiseBackend
   ```

2. **Create environment files**
   ```bash
   # Copy the example environment files
   cp peoplewise-api/.env.example peoplewise-api/.env
   cp "Front End/peoplewiseAI-react/.env.example" "Front End/peoplewiseAI-react/.env"
   ```

3. **Start the application**

   **Option A: Using the setup script (Recommended)**
   ```bash
   # Make script executable
   chmod +x docker-setup.sh
   
   # Run in production mode
   ./docker-setup.sh
   
   # OR run in development mode (with hot reload)
   ./docker-setup.sh dev
   ```

   **Option B: Using Docker Compose directly**
   ```bash
   # Production mode
   docker-compose up --build
   
   # OR development mode (with hot reload)
   docker-compose --profile dev up --build
   ```

## 📍 Access Points

Once running, you can access:

- **Frontend**: 
  - Production: http://localhost:3000
  - Development: http://localhost:5173
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **Database**: localhost:5432

## 🔑 Test Credentials

The application comes with pre-seeded test users:

| Email | Password | Role |
|-------|----------|------|
| sarah.chen@peoplewise.ai | password123 | Super Admin |
| michael.rodriguez@peoplewise.ai | password123 | Super Admin |
| thomas.richardson@peoplewise.ai | password123 | HR Admin |
| jennifer.smith@peoplewise.ai | password123 | Manager |
| amanda.garcia@peoplewise.ai | password123 | Manager |

## 🛠️ Useful Commands

```bash
# View all logs
docker-compose logs -f

# View specific service logs
docker-compose logs -f server
docker-compose logs -f ui-dev

# Stop all services
docker-compose down

# Stop and remove all data (reset database)
docker-compose down -v

# Rebuild a specific service
docker-compose build server

# Access the database
docker-compose exec db psql -U peoplewise_user -d peoplewise_db
```

## 🏗️ Architecture

The application consists of:

- **Database**: PostgreSQL with automatic schema initialization and seed data
- **Backend**: FastAPI server with JWT authentication and comprehensive HR features
- **Frontend**: React application with Vite for fast development

## 📊 Database Files

The project includes several SQL files for different use cases:

| File | Purpose | Usage |
|------|---------|--------|
| `complete_database.sql` | **Docker Development** | Used automatically by Docker Compose for local development |
| `peoplewise_db.sql` | **Production Schema** | Database schema only - use for production deployment |
| `peoplewise_seed_data.sql` | **Development Data** | Test data with user accounts - use for development/testing |

### When to use each file:

- **Docker Setup**: Uses `complete_database.sql` automatically
- **Production Deployment**: Use `peoplewise_db.sql` for clean schema
- **Manual Development Setup**: Run `peoplewise_db.sql` then `peoplewise_seed_data.sql`
- **CI/CD Pipelines**: Use `peoplewise_db.sql` for staging/production

## 🔧 Troubleshooting

1. **Port conflicts**: Ensure ports 3000, 5173, 8000, and 5432 are not in use
2. **Database connection errors**: Wait a few seconds on first run for DB initialization
3. **Changes not reflecting**: 
   - Backend auto-reloads in development
   - Frontend hot-reloads in development mode
   - Production mode requires rebuild: `docker-compose build`

## 📝 Environment Variables

### Backend (.env)
- `DATABASE_URL`: PostgreSQL connection string (configured for Docker)
- `SECRET_KEY`: JWT secret (change in production!)
- `S3_*`: AWS S3 configuration (optional for file uploads)

### Frontend (.env)
- `VITE_API_URL`: Backend API URL (default: http://localhost:8000)
- `VITE_MOCK`: Enable/disable mock mode (default: false)