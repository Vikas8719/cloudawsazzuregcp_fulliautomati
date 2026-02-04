"""
ML Training Pipeline DAG
This DAG orchestrates the complete ML workflow:
1. Data extraction
2. Data preprocessing
3. Feature engineering
4. Model training
5. Model evaluation
6. Model deployment
"""

from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.providers.cncf.kubernetes.operators.kubernetes_pod import KubernetesPodOperator
from airflow.models import Variable
import os

# Default arguments
default_args = {
    'owner': 'mlops-team',
    'depends_on_past': False,
    'start_date': datetime(2024, 1, 1),
    'email': ['your.email@example.com'],
    'email_on_failure': True,
    'email_on_retry': False,
    'retries': 2,
    'retry_delay': timedelta(minutes=5),
}

# DAG definition
dag = DAG(
    'ml_training_pipeline',
    default_args=default_args,
    description='Complete ML training pipeline',
    schedule_interval='@daily',  # Adjust as needed
    catchup=False,
    tags=['ml', 'training', 'production'],
)

# Configuration from Airflow Variables
DOCKER_IMAGE = Variable.get("ml_docker_image", default_var="your-registry.azurecr.io/ml-model:latest")
NAMESPACE = Variable.get("k8s_namespace", default_var="default")
CLOUD_PROVIDER = Variable.get("cloud_provider", default_var="azure")

# Task 1: Data Extraction
extract_data = KubernetesPodOperator(
    task_id='extract_data',
    name='extract-data',
    namespace=NAMESPACE,
    image=DOCKER_IMAGE,
    cmds=['python', '-c'],
    arguments=['from src.data.extract import extract_data; extract_data()'],
    env_vars={
        'CLOUD_PROVIDER': CLOUD_PROVIDER,
    },
    get_logs=True,
    dag=dag,
)

# Task 2: Data Preprocessing
preprocess_data = KubernetesPodOperator(
    task_id='preprocess_data',
    name='preprocess-data',
    namespace=NAMESPACE,
    image=DOCKER_IMAGE,
    cmds=['python', '-c'],
    arguments=['from src.data.preprocess import preprocess_data; preprocess_data()'],
    get_logs=True,
    dag=dag,
)

# Task 3: Feature Engineering
feature_engineering = KubernetesPodOperator(
    task_id='feature_engineering',
    name='feature-engineering',
    namespace=NAMESPACE,
    image=DOCKER_IMAGE,
    cmds=['python', '-c'],
    arguments=['from src.features.build_features import build_features; build_features()'],
    get_logs=True,
    dag=dag,
)

# Task 4: Model Training
train_model = KubernetesPodOperator(
    task_id='train_model',
    name='train-model',
    namespace=NAMESPACE,
    image=DOCKER_IMAGE,
    cmds=['python', 'src/models/train.py'],
    env_vars={
        'MLFLOW_TRACKING_URI': Variable.get("mlflow_tracking_uri"),
        'MLFLOW_EXPERIMENT_NAME': Variable.get("mlflow_experiment_name"),
    },
    resources={
        'request_memory': '4Gi',
        'request_cpu': '2',
        'limit_memory': '8Gi',
        'limit_cpu': '4',
    },
    get_logs=True,
    dag=dag,
)

# Task 5: Model Evaluation
evaluate_model = KubernetesPodOperator(
    task_id='evaluate_model',
    name='evaluate-model',
    namespace=NAMESPACE,
    image=DOCKER_IMAGE,
    cmds=['python', 'src/models/evaluate.py'],
    env_vars={
        'MLFLOW_TRACKING_URI': Variable.get("mlflow_tracking_uri"),
    },
    get_logs=True,
    dag=dag,
)

# Task 6: Model Deployment (conditional)
def check_model_metrics(**context):
    """Check if model metrics meet deployment criteria"""
    # This would fetch metrics from MLflow and decide
    # For now, returning True as placeholder
    return True

check_metrics = PythonOperator(
    task_id='check_metrics',
    python_callable=check_model_metrics,
    provide_context=True,
    dag=dag,
)

# Task 7: Deploy Model
deploy_model = KubernetesPodOperator(
    task_id='deploy_model',
    name='deploy-model',
    namespace=NAMESPACE,
    image=DOCKER_IMAGE,
    cmds=['python', 'src/models/deploy.py'],
    env_vars={
        'MLFLOW_TRACKING_URI': Variable.get("mlflow_tracking_uri"),
        'CLOUD_PROVIDER': CLOUD_PROVIDER,
    },
    get_logs=True,
    dag=dag,
)

# Define task dependencies
extract_data >> preprocess_data >> feature_engineering >> train_model >> evaluate_model >> check_metrics >> deploy_model
