#!/bin/bash
# EC2 User Data Script for Cloud Code Platform Deployment

# Set up logging
exec > >(tee /var/log/user-data.log|logger -t user-data -s 2>/dev/console) 2>&1

echo "Starting Cloud Code Platform deployment..."

# Update system packages
yum update -y

# Install required packages
amazon-linux-extras install docker -y
yum install -y git wget unzip

# Start and enable Docker
systemctl start docker
systemctl enable docker

# Add ec2-user to docker group
usermod -a -G docker ec2-user

# Install Docker Compose
curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
chmod +x /usr/local/bin/docker-compose

# Install AWS CLI v2
curl "https://awscli.amazonaws.com/awscli-exe-linux-x86_64.zip" -o "awscliv2.zip"
unzip awscliv2.zip
sudo ./aws/install
rm -rf aws awscliv2.zip

# Create application directory
mkdir -p /opt/cloud-code-platform
cd /opt/cloud-code-platform

# Configure AWS CLI (if instance profile is attached, this will use instance credentials)
aws configure set region us-east-1

# Login to ECR
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin YOUR_ACCOUNT_ID.dkr.ecr.us-east-1.amazonaws.com

# Create production environment file
cat > .env << EOF
# Database Configuration
DATABASE_URL=postgresql+psycopg2://postgres:YourSecurePassword123!@your-rds-endpoint:5432/cloud_code_platform

# Redis Configuration
REDIS_URL=redis://your-redis-endpoint:6379/0

# Security Configuration
SECRET_KEY=your-production-secret-key-here-change-this
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# AWS Configuration
AWS_ACCESS_KEY_ID=
AWS_SECRET_ACCESS_KEY=
AWS_REGION=us-east-1
S3_BUCKET_NAME=cloud-code-platform-test-cases

# Application Configuration
DEBUG=False
APP_NAME="Cloud Code Platform"
API_V1_STR=/api/v1

# Frontend Configuration
REACT_APP_API_URL=http://localhost:8000

# Production Settings
LOG_LEVEL=INFO
WORKER_CONCURRENCY=4
EOF

# Create docker-compose.override.yml for production
cat > docker-compose.override.yml << EOF
version: '3.8'

services:
  backend:
    image: YOUR_ACCOUNT_ID.dkr.ecr.us-east-1.amazonaws.com/cloud-code-platform-backend:latest
    environment:
      - ENVIRONMENT=production
    restart: unless-stopped
    logging:
      driver: "awslogs"
      options:
        awslogs-group: "/cloud-code-platform/backend"
        awslogs-region: "us-east-1"
        awslogs-stream-prefix: "backend"

  frontend:
    image: YOUR_ACCOUNT_ID.dkr.ecr.us-east-1.amazonaws.com/cloud-code-platform-frontend:latest
    environment:
      - ENVIRONMENT=production
    restart: unless-stopped
    logging:
      driver: "awslogs"
      options:
        awslogs-group: "/cloud-code-platform/frontend"
        awslogs-region: "us-east-1"
        awslogs-stream-prefix: "frontend"

  worker:
    image: YOUR_ACCOUNT_ID.dkr.ecr.us-east-1.amazonaws.com/cloud-code-platform-backend:latest
    command: celery -A app.worker.celery_app worker --loglevel=info
    environment:
      - ENVIRONMENT=production
    restart: unless-stopped
    logging:
      driver: "awslogs"
      options:
        awslogs-group: "/cloud-code-platform/worker"
        awslogs-region: "us-east-1"
        awslogs-stream-prefix: "worker"

  beat:
    image: YOUR_ACCOUNT_ID.dkr.ecr.us-east-1.amazonaws.com/cloud-code-platform-backend:latest
    command: celery -A app.worker.celery_app beat --loglevel=info
    environment:
      - ENVIRONMENT=production
    restart: unless-stopped
    logging:
      driver: "awslogs"
      options:
        awslogs-group: "/cloud-code-platform/beat"
        awslogs-region: "us-east-1"
        awslogs-stream-prefix: "beat"
EOF

# Start the application
docker-compose up -d

# Wait for services to start
sleep 30

# Check if services are running
echo "Checking service status..."
docker-compose ps

# Setup log rotation for local logs (fallback)
mkdir -p /var/log/cloud-code-platform
echo 'docker logs --tail 1000 --follow cloud-code-platform-backend 2>&1 | tee -a /var/log/cloud-code-platform/backend.log &' >> /etc/rc.local
echo 'docker logs --tail 1000 --follow cloud-code-platform-frontend 2>&1 | tee -a /var/log/cloud-code-platform/frontend.log &' >> /etc/rc.local
echo 'docker logs --tail 1000 --follow cloud-code-platform-worker 2>&1 | tee -a /var/log/cloud-code-platform/worker.log &' >> /etc/rc.local

# Create health check script
cat > /opt/cloud-code-platform/health-check.sh << 'EOF'
#!/bin/bash

# Health check script for Cloud Code Platform

BACKEND_URL="http://localhost:8000/health"
FRONTEND_URL="http://localhost:3000"

echo "=== Cloud Code Platform Health Check ==="
echo "Timestamp: $(date)"

# Check backend
echo ""
echo "Checking Backend Service..."
if curl -f -s $BACKEND_URL > /dev/null; then
    echo "✅ Backend is healthy"
    curl -s $BACKEND_URL
else
    echo "❌ Backend is not responding"
fi

# Check frontend
echo ""
echo "Checking Frontend Service..."
if curl -f -s $FRONTEND_URL > /dev/null; then
    echo "✅ Frontend is healthy"
else
    echo "❌ Frontend is not responding"
fi

# Check Docker containers
echo ""
echo "Docker Container Status:"
docker-compose ps

echo ""
echo "=== Health Check Complete ==="
EOF

chmod +x /opt/cloud-code-platform/health-check.sh

# Create monitoring script
cat > /opt/cloud-code-platform/monitor.sh << 'EOF'
#!/bin/bash

# Monitoring script for Cloud Code Platform

LOG_FILE="/var/log/cloud-code-platform/monitor.log"
BACKEND_URL="http://localhost:8000/health"
FRONTEND_URL="http://localhost:3000"

echo "$(date): Starting monitoring..." >> $LOG_FILE

while true; do
    # Check backend
    if ! curl -f -s $BACKEND_URL > /dev/null; then
        echo "$(date): Backend is down, attempting restart..." >> $LOG_FILE
        docker-compose restart backend
    fi
    
    # Check frontend
    if ! curl -f -s $FRONTEND_URL > /dev/null; then
        echo "$(date): Frontend is down, attempting restart..." >> $LOG_FILE
        docker-compose restart frontend
    fi
    
    sleep 60
done
EOF

chmod +x /opt/cloud-code-platform/monitor.sh

# Start monitoring in background
/opt/cloud-code-platform/monitor.sh &

echo "Cloud Code Platform deployment completed successfully!"
echo "You can access the application at:"
echo "  - Backend API: http://$(curl -s http://169.254.169.254/latest/meta-data/public-ipv4):8000"
echo "  - Frontend: http://$(curl -s http://169.254.169.254/latest/meta-data/public-ipv4):3000"
echo ""
echo "To check application status, run: /opt/cloud-code-platform/health-check.sh"