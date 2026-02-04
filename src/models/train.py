"""
Model Training Script
This script trains the ML model and logs everything to MLflow
"""

import os
import sys
import argparse
import mlflow
import mlflow.sklearn
#import mlflow.tensorflow
#import mlflow.pytorch
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.utils.logger import get_logger
from src.utils.config import load_config
from src.data.load_data import load_training_data
from src.features.build_features import build_features

logger = get_logger(__name__)


def train_model(config):
    """
    Train the ML model
    
    Args:
        config: Configuration dictionary
    """
    # Set MLflow tracking URI
    mlflow.set_tracking_uri(os.getenv('MLFLOW_TRACKING_URI', 'http://mlflow:5000'))
    mlflow.set_experiment(config['mlflow']['experiment_name'])
    
    with mlflow.start_run(run_name=config['model']['name']):
        # Log parameters
        mlflow.log_params(config['model']['hyperparameters'])
        
        # Load data
        logger.info("Loading training data...")
        X_train, X_val, y_train, y_val = load_training_data(config)
        
        # Build features
        logger.info("Building features...")
        X_train_processed = build_features(X_train, fit=True)
        X_val_processed = build_features(X_val, fit=False)
        
        # Train model based on framework
        framework = config['model']['framework']
        
        if framework == 'sklearn':
            model = train_sklearn_model(X_train_processed, y_train, config)
            mlflow.sklearn.log_model(model, "model")
            
        elif framework == 'tensorflow':
            model = train_tensorflow_model(X_train_processed, y_train, config)
            mlflow.tensorflow.log_model(model, "model")
            
        elif framework == 'pytorch':
            model = train_pytorch_model(X_train_processed, y_train, config)
            mlflow.pytorch.log_model(model, "model")
        
        else:
            raise ValueError(f"Unsupported framework: {framework}")
        
        # Evaluate on validation set
        logger.info("Evaluating model...")
        predictions = model.predict(X_val_processed)
        
        # Calculate metrics
        from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
        
        metrics = {
            'accuracy': accuracy_score(y_val, predictions),
            'precision': precision_score(y_val, predictions, average='weighted'),
            'recall': recall_score(y_val, predictions, average='weighted'),
            'f1_score': f1_score(y_val, predictions, average='weighted'),
        }
        
        # Log metrics
        mlflow.log_metrics(metrics)
        
        logger.info(f"Training completed. Metrics: {metrics}")
        
        # Register model if metrics are good
        if metrics['f1_score'] > config['model']['deployment_threshold']:
            logger.info("Model meets deployment criteria. Registering...")
            mlflow.register_model(
                model_uri=f"runs:/{mlflow.active_run().info.run_id}/model",
                name=config['model']['name']
            )
        
        return model, metrics


def train_sklearn_model(X_train, y_train, config):
    """Train scikit-learn model"""
    from sklearn.ensemble import RandomForestClassifier
    
    model = RandomForestClassifier(
        **config['model']['hyperparameters']
    )
    model.fit(X_train, y_train)
    return model


def train_tensorflow_model(X_train, y_train, config):
    """Train TensorFlow model"""
    import tensorflow as tf
    
    model = tf.keras.Sequential([
        tf.keras.layers.Dense(128, activation='relu'),
        tf.keras.layers.Dropout(0.2),
        tf.keras.layers.Dense(64, activation='relu'),
        tf.keras.layers.Dense(10, activation='softmax')
    ])
    
    model.compile(
        optimizer='adam',
        loss='sparse_categorical_crossentropy',
        metrics=['accuracy']
    )
    
    model.fit(
        X_train, y_train,
        epochs=config['model']['hyperparameters']['epochs'],
        batch_size=config['model']['hyperparameters']['batch_size'],
        validation_split=0.2
    )
    
    return model


def train_pytorch_model(X_train, y_train, config):
    """Train PyTorch model"""
    import torch
    import torch.nn as nn
    
    class SimpleNN(nn.Module):
        def __init__(self, input_size, hidden_size, num_classes):
            super(SimpleNN, self).__init__()
            self.fc1 = nn.Linear(input_size, hidden_size)
            self.relu = nn.ReLU()
            self.fc2 = nn.Linear(hidden_size, num_classes)
        
        def forward(self, x):
            out = self.fc1(x)
            out = self.relu(out)
            out = self.fc2(out)
            return out
    
    # Training logic here
    model = SimpleNN(
        input_size=X_train.shape[1],
        hidden_size=128,
        num_classes=10
    )
    
    return model


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument('--config', type=str, default='configs/model_config.yaml')
    args = parser.parse_args()
    
    config = load_config(args.config)
    train_model(config)