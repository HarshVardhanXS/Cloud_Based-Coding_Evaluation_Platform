#!/bin/bash

# Cloud Code Platform Deployment Script
# This script deploys the entire platform to AWS

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
AWS_REGION="us-east-1"
STACK_NAME="cloud-code-platform"
S3_BUCKET_NAME="cloud-code-platform-deployment-$(date +%s)"
KEY_PAIR_NAME="cloud-code-platform-key"

# Logging
log() {
    echo -e "${BLUE}[$(date +'%Y-%m-%d %H:%M:%S')]${NC} $1"
}

success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check prerequisites
check_prerequisites() {
    log "Checking prerequisites..."
    
    # Check AWS CLI
    if ! command -v aws &> /dev/null; then
        error "AWS CLI is not installed. Please install it first."
        exit 1
    fi
    
    # Check Docker
    if ! command -v docker &> /dev/null; then
        error "Docker is not installed. Please install it first."
        exit 1
    fi
    
    # Check Docker Compose
    if ! command -v docker-compose &> /dev/null; then
        error "Docker Compose is not installed. Please install it first."
        exit 1
    fi
    
    # Check if AWS credentials are configured
    if ! aws sts get-caller-identity &> /dev/null; then
        error "AWS credentials are not configured. Please run 'aws configure' first."
        exit 1
    fi
    
    success "Prerequisites check passed"
}

# Build Docker images
build_images() {
    log "Building Docker images..."
    
    cd "$SCRIPT_DIR/backend"
    docker build -t cloud-code-platform-backend:latest .
    
    cd "$SCRIPT_DIR/frontend"
    docker build -t cloud-code-platform-frontend:latest .
    
    success "Docker images built successfully"
}

# Create ECR repositories
create_ecr_repositories() {
    log "Creating ECR repositories..."
    
    local account_id=$(aws sts get-caller-identity --query Account --output text)
    
    # Create backend repository
    aws ecr create-repository --repository-name cloud-code-platform-backend --region $AWS_REGION || true
    
    # Create frontend repository
    aws ecr create-repository --repository-name cloud-code-platform-frontend --region $AWS_REGION || true
    
    # Get login command and login
    aws ecr get-login-password --region $AWS_REGION | docker login --username AWS --password-stdin $account_id.dkr.ecr.$AWS_REGION.amazonaws.com
    
    success "ECR repositories created"
}

# Push Docker images to ECR
push_images() {
    log "Pushing Docker images to ECR..."
    
    local account_id=$(aws sts get-caller-identity --query Account --output text)
    local ecr_url="$account_id.dkr.ecr.$AWS_REGION.amazonaws.com"
    
    # Tag and push backend
    docker tag cloud-code-platform-backend:latest $ecr_url/cloud-code-platform-backend:latest
    docker push $ecr_url/cloud-code-platform-backend:latest
    
    # Tag and push frontend
    docker tag cloud-code-platform-frontend:latest $ecr_url/cloud-code-platform-frontend:latest
    docker push $ecr_url/cloud-code-platform-frontend:latest
    
    success "Docker images pushed to ECR"
}

# Create S3 bucket for deployment files
create_s3_bucket() {
    log "Creating S3 bucket for deployment files..."
    
    aws s3 mb s3://$S3_BUCKET_NAME --region $AWS_REGION
    
    # Upload deployment files
    aws s3 cp "$SCRIPT_DIR/aws-deployment/docker-compose.override.yml" s3://$S3_BUCKET_NAME/
    aws s3 cp "$SCRIPT_DIR/aws-deployment/ec2-user-data.sh" s3://$S3_BUCKET_NAME/
    aws s3 cp "$SCRIPT_DIR/aws-deployment/.env.production" s3://$S3_BUCKET_NAME/ || warning "No .env.production file found"
    
    success "S3 bucket created and files uploaded"
}

# Deploy CloudFormation stack
deploy_stack() {
    log "Deploying CloudFormation stack..."
    
    aws cloudformation create-stack \
        --stack-name $STACK_NAME \
        --template-body file://"$SCRIPT_DIR/aws-deployment/cloudformation-template.yaml" \
        --parameters \
            ParameterKey=KeyPairName,ParameterValue=$KEY_PAIR_NAME \
            ParameterKey=VpcId,ParameterValue=$(aws ec2 describe-vpcs --filters "Name=is-default,Values=true" --query "Vpcs[0].VpcId" --output text) \
            ParameterKey=SubnetIds,ParameterValue=$(aws ec2 describe-subnets --filters "Name=vpc-id,Values=$(aws ec2 describe-vpcs --filters "Name=is-default,Values=true" --query "Vpcs[0].VpcId" --output text)" --query "Subnets[0].SubnetId" --output text) \
        --capabilities CAPABILITY_IAM \
        --region $AWS_REGION
    
    log "Waiting for stack creation to complete..."
    aws cloudformation wait stack-create-complete --stack-name $STACK_NAME --region $AWS_REGION
    
    success "CloudFormation stack deployed successfully"
}

# Get deployment outputs
get_outputs() {
    log "Getting deployment outputs..."
    
    local outputs=$(aws cloudformation describe-stacks --stack-name $STACK_NAME --region $AWS_REGION --query "Stacks[0].Outputs" --output table)
    
    echo ""
    echo "========================================"
    echo "    DEPLOYMENT COMPLETED SUCCESSFULLY   "
    echo "========================================"
    echo ""
    echo "Application URLs:"
    echo "$outputs"
    echo ""
    echo "Next steps:"
    echo "1. SSH to your EC2 instance using your key pair"
    echo "2. Run health check: curl http://localhost:8000/health/detailed"
    echo "3. Monitor logs: docker-compose logs -f"
    echo ""
    echo "For troubleshooting, check:"
    echo "- EC2 instance logs: /var/log/cloud-code-platform/"
    echo "- Application logs: /opt/cloud-code-platform/app.log"
    echo "- CloudWatch logs: https://console.aws.amazon.com/cloudwatch/"
    echo ""
}

# Cleanup function
cleanup() {
    log "Cleaning up temporary files..."
    # Add cleanup logic if needed
}

# Main deployment function
main() {
    echo "========================================"
    echo "  Cloud Code Platform Deployment Script "
    echo "========================================"
    echo ""
    
    # Set trap for cleanup
    trap cleanup EXIT
    
    # Run deployment steps
    check_prerequisites
    build_images
    create_ecr_repositories
    push_images
    create_s3_bucket
    deploy_stack
    get_outputs
    
    success "Deployment completed successfully!"
}

# Handle command line arguments
case "${1:-}" in
    "build")
        check_prerequisites
        build_images
        ;;
    "push")
        check_prerequisites
        create_ecr_repositories
        push_images
        ;;
    "deploy")
        main
        ;;
    "destroy")
        log "Destroying CloudFormation stack..."
        aws cloudformation delete-stack --stack-name $STACK_NAME --region $AWS_REGION
        aws cloudformation wait stack-delete-complete --stack-name $STACK_NAME --region $AWS_REGION
        success "Stack destroyed successfully"
        ;;
    *)
        echo "Usage: $0 {build|push|deploy|destroy}"
        echo ""
        echo "Commands:"
        echo "  build   - Build Docker images only"
        echo "  push    - Push images to ECR only"
        echo "  deploy  - Full deployment (default)"
        echo "  destroy - Destroy the CloudFormation stack"
        exit 1
        ;;
esac