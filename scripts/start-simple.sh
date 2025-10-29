#!/bin/bash

echo "🚀 Starting ZK-Voto Simple Frontend System..."
echo "=============================================="

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker first."
    exit 1
fi

# Stop any existing containers
echo "🛑 Stopping existing containers..."
docker-compose -f docker-compose.simple.yml down

# Build and start services
echo "🔨 Building and starting services..."
docker-compose -f docker-compose.simple.yml up --build -d

# Wait for services to be ready
echo "⏳ Waiting for services to be ready..."
sleep 10

# Check service status
echo "📊 Service Status:"
docker-compose -f docker-compose.simple.yml ps

echo ""
echo "✅ ZK-Voto Simple Frontend System is running!"
echo ""
echo "🌐 Frontend: http://localhost:3000"
echo "🔧 Backend API: http://localhost:8000"
echo "📚 API Docs: http://localhost:8000/docs"
echo "⛓️  Ganache: http://localhost:7545"
echo ""
echo "🎯 Open http://localhost:3000 in your browser to start voting!"
echo ""
echo "To stop the system: docker-compose -f docker-compose.simple.yml down"
