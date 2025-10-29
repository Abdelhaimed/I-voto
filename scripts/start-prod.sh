#!/bin/bash

# ZK-Voto Production Environment Startup Script

echo "🚀 Starting ZK-Voto Production Environment..."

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
docker-compose down

# Build and start services
echo "🔨 Building and starting services..."
docker-compose up --build -d

# Wait for services to be ready
echo "⏳ Waiting for services to be ready..."
sleep 15

# Check service health
echo "🔍 Checking service health..."

# Check database
if docker-compose exec -T db pg_isready -U root -d ivoto > /dev/null 2>&1; then
    echo "✅ Database is ready"
else
    echo "❌ Database is not ready"
fi

# Check Ganache
if docker-compose exec -T ganache nc -z localhost 8545 > /dev/null 2>&1; then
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
if curl -s http://localhost:3000/ > /dev/null 2>&1; then
    echo "✅ Frontend is ready"
else
    echo "❌ Frontend is not ready"
fi

echo ""
echo "🎉 Production environment is ready!"
echo ""
echo "Services:"
echo "  📊 Database:     http://localhost:5432"
echo "  ⛓️  Ganache:      http://localhost:8545"
echo "  🔧 Backend API:  http://localhost:8000"
echo "  🌐 Frontend:     http://localhost:3000"
echo "  📚 API Docs:     http://localhost:8000/docs"
echo ""
echo "To view logs:"
echo "  docker-compose logs -f"
echo ""
echo "To stop services:"
echo "  docker-compose down"
echo ""
echo "System is ready for voting! 🗳️"
