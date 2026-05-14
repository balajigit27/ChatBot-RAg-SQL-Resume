#!/bin/bash

# AWS Deployment Script for Chatbot Platform

set -e

echo "Starting deployment of LLM Chatbot Platform..."

# Variables
STACK_NAME="chatbot-platform"
REGION="us-east-1"
TEMPLATE_FILE="deployment/cloudformation.yml"
ENV_FILE=".env"

# Check if .env file exists
if [ ! -f "$ENV_FILE" ]; then
    echo "Error: .env file not found. Please create .env with required variables."
    exit 1
fi

# Load environment variables
source "$ENV_FILE"

# Check required AWS credentials
if [ -z "$AWS_ACCESS_KEY_ID" ] || [ -z "$AWS_SECRET_ACCESS_KEY" ]; then
    echo "Error: AWS credentials not set in .env file"
    exit 1
fi

# Build Docker image
echo "Building Docker image..."
docker build -t chatbot-api:latest .

# Push to ECR (optional - if you have ECR set up)
# AWS_ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
# ECR_REPO="$AWS_ACCOUNT_ID.dkr.ecr.$REGION.amazonaws.com/chatbot-api"
# aws ecr get-login-password --region $REGION | docker login --username AWS --password-stdin $ECR_REPO
# docker tag chatbot-api:latest $ECR_REPO:latest
# docker push $ECR_REPO:latest

# Deploy CloudFormation Stack
echo "Deploying AWS infrastructure..."
aws cloudformation deploy \
    --template-file "$TEMPLATE_FILE" \
    --stack-name "$STACK_NAME" \
    --parameter-overrides \
        EnvironmentName=production \
        DBMasterUsername="$DB_USER" \
        DBMasterPassword="$DB_PASSWORD" \
        OpenAIAPIKey="$OPENAI_API_KEY" \
        PineconeAPIKey="$PINECONE_API_KEY" \
    --capabilities CAPABILITY_IAM \
    --region "$REGION"

echo "CloudFormation stack deployed successfully!"

# Get stack outputs
echo "Retrieving stack outputs..."
aws cloudformation describe-stacks \
    --stack-name "$STACK_NAME" \
    --query 'Stacks[0].Outputs' \
    --region "$REGION"

echo "Deployment completed!"
