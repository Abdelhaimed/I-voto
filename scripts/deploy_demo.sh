#!/bin/bash

# i-Voto Demo Deployment Script
# This script backs up the current database and deploys the system with Docker

set -e  # Exit on error

echo "🚀 i-Voto Demo Deployment Script"
echo "=================================="
echo ""

# Configuration
DB_CONTAINER_NAME="zk-voto-db-simple"
DB_USER="root"
DB_NAME="ivoto"
BACKUP_DIR="./database_backups"
BACKUP_FILE="${BACKUP_DIR}/ivoto_backup_$(date +%Y%m%d_%H%M%S).sql"
DOCKER_COMPOSE_FILE="docker-compose.simple.yml"

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Check if Docker is running
echo "📦 Checking Docker..."
if ! docker info > /dev/null 2>&1; then
    echo -e "${RED}❌ Docker is not running. Please start Docker first.${NC}"
    exit 1
fi
echo -e "${GREEN}✅ Docker is running${NC}"
echo ""

# Stop any existing containers
echo "🛑 Stopping existing containers..."
docker-compose -f ${DOCKER_COMPOSE_FILE} down -v || true
echo ""

# Check if database container exists or if we have an existing database
if docker ps -a --format '{{.Names}}' | grep -q "^${DB_CONTAINER_NAME}$"; then
    echo "🔍 Found existing database container"
    
    # Start the container temporarily to backup
    echo "🔄 Starting database container for backup..."
    docker start ${DB_CONTAINER_NAME} || docker-compose -f ${DOCKER_COMPOSE_FILE} up -d db
    
    # Wait for database to be ready
    echo "⏳ Waiting for database to be ready..."
    sleep 5
    
    # Create backup directory
    mkdir -p ${BACKUP_DIR}
    
    # Backup database
    echo "💾 Creating database backup..."
    docker exec ${DB_CONTAINER_NAME} pg_dump -U ${DB_USER} ${DB_NAME} > ${BACKUP_FILE} 2>/dev/null || {
        echo -e "${YELLOW}⚠️  Could not backup from container. Trying to backup from local database...${NC}"
        
        # Try to backup from local PostgreSQL if available
        if command -v pg_dump > /dev/null 2>&1; then
            export PGPASSWORD="${DB_PASSWORD:-hama123*}"
            pg_dump -h localhost -U ${DB_USER} -p 5432 ${DB_NAME} > ${BACKUP_FILE} 2>/dev/null || {
                echo -e "${YELLOW}⚠️  Could not backup database. Continuing without backup...${NC}"
            }
        else
            echo -e "${YELLOW}⚠️  pg_dump not found. Skipping backup...${NC}"
        fi
    }
    
    if [ -f "${BACKUP_FILE}" ] && [ -s "${BACKUP_FILE}" ]; then
        echo -e "${GREEN}✅ Database backed up to: ${BACKUP_FILE}${NC}"
        BACKUP_SIZE=$(du -h "${BACKUP_FILE}" | cut -f1)
        echo "   Backup size: ${BACKUP_SIZE}"
    else
        echo -e "${YELLOW}⚠️  Backup file is empty or does not exist. This might be the first deployment.${NC}"
    fi
    echo ""
    
    # Stop the container before rebuilding
    docker stop ${DB_CONTAINER_NAME} || true
else
    echo -e "${YELLOW}⚠️  No existing database container found. This appears to be a fresh deployment.${NC}"
    echo ""
fi

# Check if we have an existing backup to restore
if [ -f "${BACKUP_FILE}" ] && [ -s "${BACKUP_FILE}" ]; then
    RESTORE_BACKUP="${BACKUP_FILE}"
elif [ -n "$(ls -A ${BACKUP_DIR}/*.sql 2>/dev/null)" ]; then
    # Use the most recent backup
    RESTORE_BACKUP=$(ls -t ${BACKUP_DIR}/*.sql 2>/dev/null | head -1)
    echo "📂 Found existing backup: ${RESTORE_BACKUP}"
else
    RESTORE_BACKUP=""
    echo -e "${YELLOW}ℹ️  No backup found. Starting with fresh database.${NC}"
fi

# Build and start services
echo "🔨 Building Docker containers..."
docker-compose -f ${DOCKER_COMPOSE_FILE} build
echo ""

echo "🚀 Starting services..."
docker-compose -f ${DOCKER_COMPOSE_FILE} up -d
echo ""

# Wait for services to be ready
echo "⏳ Waiting for services to be ready..."
sleep 15

# Wait for database to be healthy
echo "💾 Waiting for database to be ready..."
max_attempts=30
attempt=0
while [ $attempt -lt $max_attempts ]; do
    if docker exec ${DB_CONTAINER_NAME} pg_isready -U ${DB_USER} > /dev/null 2>&1; then
        echo -e "${GREEN}✅ Database is ready${NC}"
        break
    fi
    attempt=$((attempt + 1))
    echo "   Attempt ${attempt}/${max_attempts}..."
    sleep 2
done

if [ $attempt -eq $max_attempts ]; then
    echo -e "${RED}❌ Database failed to start${NC}"
    exit 1
fi

# Restore database if backup exists
if [ -n "${RESTORE_BACKUP}" ] && [ -f "${RESTORE_BACKUP}" ]; then
    echo ""
    echo "📥 Restoring database from backup..."
    echo "   Source: ${RESTORE_BACKUP}"
    
    # Wait a bit more for database to be fully ready
    sleep 5
    
    # Restore database
    docker exec -i ${DB_CONTAINER_NAME} psql -U ${DB_USER} -d postgres -c "DROP DATABASE IF EXISTS ${DB_NAME};" 2>/dev/null || true
    docker exec -i ${DB_CONTAINER_NAME} psql -U ${DB_USER} -d postgres -c "CREATE DATABASE ${DB_NAME};" 2>/dev/null || true
    
    if docker exec -i ${DB_CONTAINER_NAME} psql -U ${DB_USER} ${DB_NAME} < "${RESTORE_BACKUP}" 2>/dev/null; then
        echo -e "${GREEN}✅ Database restored successfully${NC}"
    else
        echo -e "${YELLOW}⚠️  Database restore encountered issues. Trying alternative method...${NC}"
        cat "${RESTORE_BACKUP}" | docker exec -i ${DB_CONTAINER_NAME} psql -U ${DB_USER} ${DB_NAME} || {
            echo -e "${YELLOW}⚠️  Could not restore database. Starting with fresh database.${NC}"
        }
    fi
    echo ""
fi

# Wait for Ganache to be ready
echo "⛓️  Waiting for Ganache blockchain to be ready..."
sleep 5

# Wait for backend to be ready
echo "🔧 Waiting for backend API to be ready..."
max_attempts=30
attempt=0
while [ $attempt -lt $max_attempts ]; do
    if curl -s http://localhost:8000/docs > /dev/null 2>&1; then
        echo -e "${GREEN}✅ Backend API is ready${NC}"
        break
    fi
    attempt=$((attempt + 1))
    echo "   Attempt ${attempt}/${max_attempts}..."
    sleep 2
done

# Check service status
echo ""
echo "📊 Service Status:"
echo "=================="
docker-compose -f ${DOCKER_COMPOSE_FILE} ps
echo ""

# Display connection information
echo ""
echo -e "${GREEN}✅ i-Voto Demo Deployment Complete!${NC}"
echo ""
echo "🌐 Access URLs:"
echo "   Frontend:     http://localhost:3000"
echo "   Backend API:  http://localhost:8000"
echo "   API Docs:     http://localhost:8000/docs"
echo "   Ganache RPC:  http://localhost:8545"
echo ""
echo "📁 Database Backup Location: ${BACKUP_DIR}/"
if [ -f "${BACKUP_FILE}" ]; then
    echo "   Latest Backup: ${BACKUP_FILE}"
fi
echo ""
echo "📚 Next Steps:"
echo "   1. Configure MetaMask (see DEPLOYMENT.md)"
echo "   2. Import Ganache accounts using private keys"
echo "   3. Access frontend at http://localhost:3000"
echo ""
echo "🛑 To stop the system:"
echo "   docker-compose -f ${DOCKER_COMPOSE_FILE} down"
echo ""
echo "💾 To restore from a specific backup:"
echo "   Use the restore script or manually restore using:"
echo "   docker exec -i ${DB_CONTAINER_NAME} psql -U ${DB_USER} ${DB_NAME} < <backup_file>"
echo ""

