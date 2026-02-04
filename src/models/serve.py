"""
Model Serving Script
FastAPI-based REST API for model inference
"""

import os
import sys
import mlflow
import uvicorn
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Any
from pathlib import Path

# Add src to path
sys.path.append(str(Path(__file__).parent.parent))

from utils.logger import get_logger

logger = get_logger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="ML Model Serving API",
    description="Production-ready ML model serving",
    version="1.0.0"
)

# Global model variable
model = None
model_name = os.getenv('MODEL_NAME', 'my-ml-model')
model_version = os.getenv('MODEL_VERSION', 'latest')


class PredictionRequest(BaseModel):
    """Request schema for predictions"""
    features: List[List[float]]
    
    class Config:
        schema_extra = {
            "example": {
                "features": [[1.0, 2.0, 3.0, 4.0]]
            }
        }


class PredictionResponse(BaseModel):
    """Response schema for predictions"""
    predictions: List[Any]
    model_name: str
    model_version: str


@app.on_event("startup")
async def load_model():
    """Load model on startup"""
    global model
    
    try:
        mlflow_uri = os.getenv('MLFLOW_TRACKING_URI', 'http://mlflow:5000')
        mlflow.set_tracking_uri(mlflow_uri)
        
        # Load model from MLflow
        if model_version == 'latest':
            model_uri = f"models:/{model_name}/Production"
        else:
            model_uri = f"models:/{model_name}/{model_version}"
        
        logger.info(f"Loading model from: {model_uri}")
        model = mlflow.pyfunc.load_model(model_uri)
        logger.info("Model loaded successfully!")
        
    except Exception as e:
        logger.error(f"Failed to load model: {str(e)}")
        raise


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "ML Model Serving API",
        "model": model_name,
        "version": model_version,
        "status": "running"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    if model is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    
    return {"status": "healthy"}


@app.get("/ready")
async def readiness_check():
    """Readiness check endpoint"""
    if model is None:
        raise HTTPException(status_code=503, detail="Model not ready")
    
    return {"status": "ready"}


@app.post("/predict", response_model=PredictionResponse)
async def predict(request: PredictionRequest):
    """
    Make predictions
    
    Args:
        request: PredictionRequest with features
    
    Returns:
        PredictionResponse with predictions
    """
    if model is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    
    try:
        import pandas as pd
        
        # Convert to DataFrame
        df = pd.DataFrame(request.features)
        
        # Make predictions
        predictions = model.predict(df)
        
        return PredictionResponse(
            predictions=predictions.tolist(),
            model_name=model_name,
            model_version=model_version
        )
        
    except Exception as e:
        logger.error(f"Prediction error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/model/info")
async def model_info():
    """Get model information"""
    if model is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    
    return {
        "model_name": model_name,
        "model_version": model_version,
        "mlflow_uri": os.getenv('MLFLOW_TRACKING_URI')
    }


if __name__ == "__main__":
    # Run the server
    port = int(os.getenv('MODEL_SERVING_PORT', 8000))
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=port,
        log_level="info"
    )