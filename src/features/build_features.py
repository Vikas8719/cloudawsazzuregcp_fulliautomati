"""
Feature Engineering Module
Build and transform features
"""

import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler, MinMaxScaler, RobustScaler
from sklearn.preprocessing import OneHotEncoder, LabelEncoder
import pickle
from pathlib import Path

# Global transformers (will be fitted once)
_scaler = None
_encoder = None
_is_fitted = False

def build_features(df, fit=False):
    """
    Build features from raw data
    
    Args:
        df: Input DataFrame
        fit: Whether to fit transformers (True for training data)
    
    Returns:
        Transformed DataFrame
    """
    global _scaler, _encoder, _is_fitted
    
    # Make a copy
    df_processed = df.copy()
    
    # Identify numerical and categorical columns
    numerical_cols = df_processed.select_dtypes(include=[np.number]).columns.tolist()
    categorical_cols = df_processed.select_dtypes(include=['object', 'category']).columns.tolist()
    
    # Numerical features: scaling
    if numerical_cols:
        if fit or _scaler is None:
            _scaler = StandardScaler()  # Can be changed to MinMaxScaler, RobustScaler
            df_processed[numerical_cols] = _scaler.fit_transform(df_processed[numerical_cols])
        else:
            df_processed[numerical_cols] = _scaler.transform(df_processed[numerical_cols])
    
    # Categorical features: encoding
    if categorical_cols:
        if fit or _encoder is None:
            # Simple label encoding for now
            # Can be changed to OneHotEncoder for better results
            _encoder = {}
            for col in categorical_cols:
                le = LabelEncoder()
                df_processed[col] = le.fit_transform(df_processed[col].astype(str))
                _encoder[col] = le
        else:
            for col in categorical_cols:
                # Handle unseen categories
                le = _encoder[col]
                df_processed[col] = df_processed[col].astype(str).map(
                    lambda x: le.transform([x])[0] if x in le.classes_ else -1
                )
    
    if fit:
        _is_fitted = True
        # Save transformers
        save_transformers()
    
    return df_processed


def save_transformers():
    """Save fitted transformers to disk"""
    transformers_dir = Path('models/transformers')
    transformers_dir.mkdir(parents=True, exist_ok=True)
    
    if _scaler is not None:
        with open(transformers_dir / 'scaler.pkl', 'wb') as f:
            pickle.dump(_scaler, f)
    
    if _encoder is not None:
        with open(transformers_dir / 'encoder.pkl', 'wb') as f:
            pickle.dump(_encoder, f)


def load_transformers():
    """Load fitted transformers from disk"""
    global _scaler, _encoder, _is_fitted
    
    transformers_dir = Path('models/transformers')
    
    try:
        with open(transformers_dir / 'scaler.pkl', 'rb') as f:
            _scaler = pickle.load(f)
        
        with open(transformers_dir / 'encoder.pkl', 'rb') as f:
            _encoder = pickle.load(f)
        
        _is_fitted = True
        return True
    except FileNotFoundError:
        return False