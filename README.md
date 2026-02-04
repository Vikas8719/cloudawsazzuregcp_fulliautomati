# MLOps Template 🚀

A production-ready MLOps template with complete CI/CD pipeline supporting **Azure, AWS, and GCP**.

## 🎯 Features

- ✅ **Multi-Cloud Support**: Azure, AWS, GCP
- ✅ **Complete CI/CD**: GitHub Actions workflows
- ✅ **GitOps**: ArgoCD for automated deployments
- ✅ **Secrets Management**: External Secrets Operator (ESO)
- ✅ **ML Frameworks**: TensorFlow, PyTorch, scikit-learn, XGBoost
- ✅ **Experiment Tracking**: MLflow integration
- ✅ **Workflow Orchestration**: Apache Airflow
- ✅ **Container Orchestration**: Kubernetes + Helm
- ✅ **API Serving**: FastAPI-based model serving
- ✅ **Monitoring**: Prometheus + Grafana ready

## 📁 Project Structure

```
mlops-template/
├── .github/workflows/      # CI/CD pipelines
│   ├── ci.yml             # Build and test
│   └── cd.yml             # Deploy to Kubernetes
├── kubernetes/            # Kubernetes manifests
│   ├── base/              # Base configurations
│   └── overlays/          # Environment-specific
├── helm/                  # Helm charts
│   ├── Chart.yaml
│   ├── values.yaml        # Default values
│   └── templates/         # Kubernetes templates
├── airflow/dags/          # Airflow DAGs
├── mlflow/                # MLflow experiments
├── docker/                # Dockerfiles
│   ├── Dockerfile         # Production serving
│   └── Dockerfile.train   # Training jobs
├── scripts/               # Automation scripts
│   └── init-secrets.sh    # Initialize cloud secrets
├── src/                   # Source code (EDIT THIS!)
│   ├── data/              # Data processing
│   ├── features/          # Feature engineering
│   ├── models/            # Model training/serving
│   └── utils/             # Utilities
├── tests/                 # Tests
│   ├── unit/
│   └── integration/
├── configs/               # Configuration files
│   └── model_config.yaml  # Model configuration
├── .env.example           # Environment variables template
├── .gitignore
├── cookiecutter.json      # Template configuration
├── requirements.txt       # Python dependencies
└── README.md              # This file
```

## 🚀 Quick Start

### 1. Clone/Use Template

```bash
# Option A: Use as GitHub template
# Click "Use this template" on GitHub

# Option B: Clone directly
git clone <your-repo-url>
cd mlops-template
```

### 2. Setup Environment

```bash
# Copy environment template
cp .env.example .env

# Edit .env with your credentials
nano .env
```

### 3. Initialize Secrets

```bash
# Make script executable
chmod +x scripts/init-secrets.sh

# For Azure
./scripts/init-secrets.sh azure

# For AWS
./scripts/init-secrets.sh aws

# For GCP
./scripts/init-secrets.sh gcp
```

### 4. Customize Your Model

Edit files in `src/` directory:
- `src/models/train.py` - Your training logic
- `src/models/serve.py` - API endpoints
- `src/data/` - Data loading
- `src/features/` - Feature engineering
- `configs/model_config.yaml` - Model configuration

### 5. Deploy

```bash
# Add all files
git add .

# Commit changes
git commit -m "feat: initial model setup"

# Push to trigger CI/CD
git push origin main
```

## 📋 Prerequisites

### Local Development
- Python 3.11+
- Docker
- kubectl
- helm

### Cloud Resources

#### Azure
- Azure subscription
- Azure Container Registry (ACR)
- Azure Kubernetes Service (AKS)
- Azure Key Vault

#### AWS
- AWS account
- Amazon ECR
- Amazon EKS
- AWS Secrets Manager

#### GCP
- GCP project
- Google Artifact Registry
- Google Kubernetes Engine (GKE)
- Google Secret Manager

## 🔧 Configuration

### GitHub Secrets

Add these secrets to your GitHub repository (Settings → Secrets → Actions):

#### Azure
```
AZURE_SUBSCRIPTION_ID
AZURE_TENANT_ID
AZURE_CLIENT_ID
AZURE_CLIENT_SECRET
AZURE_REGISTRY
AZURE_RESOURCE_GROUP
AZURE_KEY_VAULT_NAME
```

#### AWS
```
AWS_ACCOUNT_ID
AWS_ACCESS_KEY_ID
AWS_SECRET_ACCESS_KEY
AWS_REGION
AWS_ECR_REPOSITORY
```

#### GCP
```
GCP_PROJECT_ID
GCP_SERVICE_ACCOUNT_KEY
GCP_REGION
```

### Model Configuration

Edit `configs/model_config.yaml`:

```yaml
model:
  name: "your-model-name"
  framework: "sklearn"  # or tensorflow, pytorch
  hyperparameters:
    # Your hyperparameters here
```

## 🔄 CI/CD Pipeline

### On Push to `main` branch:

1. **CI Pipeline** (`.github/workflows/ci.yml`):
   - Lint code
   - Run tests
   - Check formatting
   - Generate coverage report

2. **CD Pipeline** (`.github/workflows/cd.yml`):
   - Build Docker image
   - Push to container registry
   - Update Helm values
   - Trigger ArgoCD sync
   - Auto-deploy to Kubernetes

### Cloud Provider Selection

Use commit message prefixes:
- `[azure]` - Deploy to Azure
- `[aws]` - Deploy to AWS
- `[gcp]` - Deploy to GCP

Example:
```bash
git commit -m "[azure] feat: updated model"
```

## 🎨 Customization

### Adding New Dependencies

```bash
# Add to requirements.txt
echo "new-package==1.0.0" >> requirements.txt

# Rebuild Docker image on next push
```

### Adding New Airflow DAGs

1. Create DAG in `airflow/dags/`
2. Push to repository
3. Airflow will auto-detect

### Changing Cloud Provider

1. Update `.env` file
2. Run `./scripts/init-secrets.sh <provider>`
3. Update `helm/values.yaml`:
   ```yaml
   global:
     cloudProvider: aws  # or azure, gcp
   ```
4. Push changes

## 📊 Monitoring

### MLflow
Access at: `http://mlflow:5000`

### Airflow
Access at: `http://airflow:8080`

### Model API
Access at: `http://your-domain/predict`

Example request:
```bash
curl -X POST "http://your-domain/predict" \
  -H "Content-Type: application/json" \
  -d '{"features": [[1.0, 2.0, 3.0, 4.0]]}'
```

## 🐛 Troubleshooting

### Secrets not loading
```bash
# Check External Secrets
kubectl get externalsecrets
kubectl describe externalsecret ml-secrets

# Check if SecretStore is configured
kubectl get secretstores
```

### Model not deploying
```bash
# Check pods
kubectl get pods

# Check logs
kubectl logs -l app=ml-model

# Check ArgoCD
kubectl get applications -n argocd
```

### CI/CD failing
```bash
# Check GitHub Actions logs
# Settings → Actions → Select failed workflow → View logs
```

## 📚 Documentation

- [MLflow Docs](https://mlflow.org/docs/latest/index.html)
- [Airflow Docs](https://airflow.apache.org/docs/)
- [Kubernetes Docs](https://kubernetes.io/docs/)
- [Helm Docs](https://helm.sh/docs/)
- [ArgoCD Docs](https://argo-cd.readthedocs.io/)
- [External Secrets Operator](https://external-secrets.io/)

## 🤝 Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'feat: add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

## 📝 License

MIT License - feel free to use this template for your projects!

## 🙋 Support

For issues and questions:
- Open an issue on GitHub
- Check documentation links above
- Review example code in `src/` directory

## ✨ What's Next?

After setup:
1. ✅ Customize `src/` with your ML code
2. ✅ Update `configs/model_config.yaml`
3. ✅ Test locally with Docker
4. ✅ Push to trigger deployment
5. ✅ Monitor in MLflow and Grafana
6. ✅ Iterate and improve!

---

**Happy MLOps! 🚀**
#python -m src.check.smoke_test   -----final command to run smoke test to check if everything is working fine
