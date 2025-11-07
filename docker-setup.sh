#!/bin/bash

# PeopleWise Docker Setup Script
# This script sets up the complete PeopleWise application with Docker

echo "🚀 Setting up PeopleWise application..."

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker Desktop and try again."
    exit 1
fi

# Create .env files if they don't exist
if [ ! -f "peoplewise-api/.env" ]; then
    echo "📝 Creating backend .env file..."
    cp peoplewise-api/.env.example peoplewise-api/.env
    echo "⚠️  Please update peoplewise-api/.env with your actual configuration"
fi

if [ ! -f "Front End/peoplewiseAI-react/.env" ]; then
    echo "📝 Creating frontend .env file..."
    cp "Front End/peoplewiseAI-react/.env.example" "Front End/peoplewiseAI-react/.env"
fi

# Stop any existing containers
echo "🛑 Stopping existing containers..."
docker-compose down

# Build and start services
echo "🔨 Building and starting services..."
if [ "$1" == "dev" ]; then
    echo "Starting in development mode..."
    docker-compose --profile dev up --build -d
else
    echo "Starting in production mode..."
    docker-compose up --build -d
fi

# Wait for services to be ready
echo "⏳ Waiting for services to start..."
sleep 10

# Check service health
echo "🏥 Checking service health..."
docker-compose ps

echo ""
echo "✅ Setup complete!"
echo ""
echo "📍 Access points:"
echo "   - Frontend: http://localhost:3000 (production) or http://localhost:5173 (dev)"
echo "   - Backend API: http://localhost:8000"
echo "   - API Docs: http://localhost:8000/docs"
echo ""
echo "🔑 Test credentials:"
echo "   - Email: sarah.chen@peoplewise.ai"
echo "   - Password: password123"
echo "   - Role: Super Admin"
echo ""
echo "📝 Other test users:"
echo "   - michael.rodriguez@peoplewise.ai (Super Admin)"
echo "   - thomas.richardson@peoplewise.ai (HR Admin)"
echo "   - jennifer.smith@peoplewise.ai (Manager)"
echo "   - amanda.garcia@peoplewise.ai (Manager)"
echo "   All use password: password123"
echo ""
echo "🛠️  Useful commands:"
echo "   - View logs: docker-compose logs -f"
echo "   - Stop all: docker-compose down"
echo "   - Reset database: docker-compose down -v"
echo ""