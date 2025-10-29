#!/bin/bash

# ZK-Voto Development Environment Startup Script

echo "🚀 Starting ZK-Voto Development Environment..."

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker first."
    exit 1
fi

# Check if docker-compose is available
if ! command -v docker-compose &> /dev/null; then
    echo "❌ docker-compose is not installed. Please install docker-compose first."
    exit 1
fi

echo "✅ Docker is running"

# Stop any existing containers
echo "🛑 Stopping existing containers..."
docker-compose -f docker-compose.dev.yml down

# Build and start services
echo "🔨 Building and starting services..."
docker-compose -f docker-compose.dev.yml up --build -d

# Wait for services to be ready
echo "⏳ Waiting for services to be ready..."
sleep 10

# Check service health
echo "🔍 Checking service health..."

# Check database
if docker-compose -f docker-compose.dev.yml exec -T db pg_isready -U root -d ivoto > /dev/null 2>&1; then
    echo "✅ Database is ready"
else
    echo "❌ Database is not ready"
fi

# Check Ganache
if docker-compose -f docker-compose.dev.yml exec -T ganache nc -z localhost 8545 > /dev/null 2>&1; then
    echo "✅ Ganache is ready"
else
    echo "❌ Ganache is not ready"
fi

# Check backend
if curl -s http://localhost:8000/ > /dev/null 2>&1; then
    echo "✅ Backend is ready"
else
    echo "❌ Backend is not ready"
fi

# Check frontend
if curl -s http://localhost:5173/ > /dev/null 2>&1; then
    echo "✅ Frontend is ready"
else
    echo "❌ Frontend is not ready"
fi

echo ""
echo "🎉 Development environment is starting up!"
echo ""
echo "Services:"
echo "  📊 Database:     http://localhost:5432"
echo "  ⛓️  Ganache:      http://localhost:8545"
echo "  🔧 Backend API:  http://localhost:8000"
echo "  🌐 Frontend:     http://localhost:5173"
echo "  📚 API Docs:     http://localhost:8000/docs"
echo ""
echo "To view logs:"
echo "  docker-compose -f docker-compose.dev.yml logs -f"
echo ""
echo "To stop services:"
echo "  docker-compose -f docker-compose.dev.yml down"
echo ""
echo "Happy coding! 🚀"
