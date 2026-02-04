#!/bin/bash
# ==============================================================================
# Script: init-secrets.sh
# Description: Initialize secrets in cloud provider key vaults
# Usage: ./scripts/init-secrets.sh [azure|aws|gcp]
# ==============================================================================

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Functions
log_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

log_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if .env file exists
if [ ! -f ".env" ]; then
    log_error ".env file not found! Please create it from .env.example"
    exit 1
fi

# Load .env file
log_info "Loading environment variables from .env"
export $(cat .env | grep -v '^#' | xargs)

# Get cloud provider from argument
CLOUD_PROVIDER=${1:-azure}

log_info "Initializing secrets for: $CLOUD_PROVIDER"

# ==============================================================================
# AZURE KEY VAULT
# ==============================================================================
if [ "$CLOUD_PROVIDER" == "azure" ]; then
    log_info "Setting up Azure Key Vault secrets..."
    
    # Check if Azure CLI is installed
    if ! command -v az &> /dev/null; then
        log_error "Azure CLI not found. Please install: https://docs.microsoft.com/en-us/cli/azure/install-azure-cli"
        exit 1
    fi
    
    # Login to Azure
    log_info "Logging in to Azure..."
    az login
    
    # Set subscription
    if [ -n "$AZURE_SUBSCRIPTION_ID" ]; then
        az account set --subscription "$AZURE_SUBSCRIPTION_ID"
    fi
    
    # Create Key Vault if it doesn't exist
    log_info "Checking Key Vault: $AZURE_KEY_VAULT_NAME"
    if ! az keyvault show --name "$AZURE_KEY_VAULT_NAME" &> /dev/null; then
        log_warn "Key Vault not found. Creating..."
        az keyvault create \
            --name "$AZURE_KEY_VAULT_NAME" \
            --resource-group "$AZURE_RESOURCE_GROUP" \
            --location "eastus"
    fi
    
    # Upload secrets
    log_info "Uploading secrets to Key Vault..."
    
    # MLflow
    [ -n "$MLFLOW_TRACKING_URI" ] && az keyvault secret set --vault-name "$AZURE_KEY_VAULT_NAME" --name "mlflow-tracking-uri" --value "$MLFLOW_TRACKING_URI" > /dev/null
    
    # Database
    [ -n "$DB_PASSWORD" ] && az keyvault secret set --vault-name "$AZURE_KEY_VAULT_NAME" --name "database-password" --value "$DB_PASSWORD" > /dev/null
    
    # Model API
    [ -n "$API_KEY" ] && az keyvault secret set --vault-name "$AZURE_KEY_VAULT_NAME" --name "model-api-key" --value "$API_KEY" > /dev/null
    
    log_info "Azure secrets initialized successfully!"

# ==============================================================================
# AWS SECRETS MANAGER
# ==============================================================================
elif [ "$CLOUD_PROVIDER" == "aws" ]; then
    log_info "Setting up AWS Secrets Manager..."
    
    # Check if AWS CLI is installed
    if ! command -v aws &> /dev/null; then
        log_error "AWS CLI not found. Please install: https://aws.amazon.com/cli/"
        exit 1
    fi
    
    # Configure AWS
    export AWS_DEFAULT_REGION=${AWS_REGION:-us-east-1}
    
    # Create secrets
    log_info "Creating secrets in AWS Secrets Manager..."
    
    # MLflow
    if [ -n "$MLFLOW_TRACKING_URI" ]; then
        aws secretsmanager create-secret \
            --name "mlflow-tracking-uri" \
            --secret-string "$MLFLOW_TRACKING_URI" \
            --region "$AWS_REGION" 2>/dev/null || \
        aws secretsmanager update-secret \
            --secret-id "mlflow-tracking-uri" \
            --secret-string "$MLFLOW_TRACKING_URI" \
            --region "$AWS_REGION"
    fi
    
    # Database
    if [ -n "$DB_PASSWORD" ]; then
        aws secretsmanager create-secret \
            --name "database-password" \
            --secret-string "$DB_PASSWORD" \
            --region "$AWS_REGION" 2>/dev/null || \
        aws secretsmanager update-secret \
            --secret-id "database-password" \
            --secret-string "$DB_PASSWORD" \
            --region "$AWS_REGION"
    fi
    
    log_info "AWS secrets initialized successfully!"

# ==============================================================================
# GCP SECRET MANAGER
# ==============================================================================
elif [ "$CLOUD_PROVIDER" == "gcp" ]; then
    log_info "Setting up GCP Secret Manager..."
    
    # Check if gcloud is installed
    if ! command -v gcloud &> /dev/null; then
        log_error "gcloud CLI not found. Please install: https://cloud.google.com/sdk/docs/install"
        exit 1
    fi
    
    # Login to GCP
    log_info "Logging in to GCP..."
    gcloud auth login
    
    # Set project
    if [ -n "$GCP_PROJECT_ID" ]; then
        gcloud config set project "$GCP_PROJECT_ID"
    fi
    
    # Create secrets
    log_info "Creating secrets in GCP Secret Manager..."
    
    # MLflow
    if [ -n "$MLFLOW_TRACKING_URI" ]; then
        echo -n "$MLFLOW_TRACKING_URI" | gcloud secrets create mlflow-tracking-uri \
            --data-file=- \
            --replication-policy="automatic" 2>/dev/null || \
        echo -n "$MLFLOW_TRACKING_URI" | gcloud secrets versions add mlflow-tracking-uri \
            --data-file=-
    fi
    
    # Database
    if [ -n "$DB_PASSWORD" ]; then
        echo -n "$DB_PASSWORD" | gcloud secrets create database-password \
            --data-file=- \
            --replication-policy="automatic" 2>/dev/null || \
        echo -n "$DB_PASSWORD" | gcloud secrets versions add database-password \
            --data-file=-
    fi
    
    log_info "GCP secrets initialized successfully!"

else
    log_error "Invalid cloud provider: $CLOUD_PROVIDER"
    log_info "Usage: ./scripts/init-secrets.sh [azure|aws|gcp]"
    exit 1
fi

log_info "✅ All secrets initialized successfully!"
log_info "Next steps:"
log_info "1. Review and update kubernetes/base/external-secrets.yaml"
log_info "2. Deploy to Kubernetes: kubectl apply -f kubernetes/base/"
log_info "3. Verify: kubectl get externalsecrets"
