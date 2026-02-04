"""
Data Loading Module
Auto-detect source (local / API / cloud) and return training data
Supports Pandas, Polars, PySpark (commented for future)
"""

import os
import pandas as pd
from pathlib import Path
from sklearn.model_selection import train_test_split
from src.utils.logger import get_logger

logger = get_logger(__name__)

# Optional future imports
# import polars as pl
# from pyspark.sql import SparkSession

def load_training_data(config):
    """
    Load data based on config switch
    Supports:
        - Local CSV (implemented)
        - API (skeleton)
        - Future: Polars / PySpark
    """
    source = config["data"].get("source", "local").lower()

    if source == "local":
        return load_from_local(config)
    elif source == "api":
        return load_from_api(config)
    elif source in ["azure", "aws", "gcp"]:
        cloud_provider = source
        logger.info(f"Loading data from cloud provider: {cloud_provider}")
        if cloud_provider == "azure":
            return load_from_azure(config)
        elif cloud_provider == "aws":
            return load_from_aws(config)
        else:
            return load_from_gcp(config)
    else:
        raise ValueError(f"Unknown data source: {source}")

def load_from_local(config):
    """Load data from local CSV"""
    train_cfg = config["data"].get("local", {})
    train_path = Path(train_cfg.get("path", "./data/data.csv")).expanduser()
    target_col = train_cfg.get("target_column", None)

    if not train_path.exists():
        raise FileNotFoundError(f"Training file not found: {train_path}")

    # Pandas load
    df = pd.read_csv(train_path)

    # Future: Polars
    # df = pl.read_csv(train_path)

    # Future: PySpark
    # spark = SparkSession.builder.getOrCreate()
    # df = spark.read.csv(train_path, header=True, inferSchema=True)

    if target_col is None:
        # default: last column
        target_col = df.columns[-1]

    if target_col not in df.columns:
        raise ValueError(f"Target column '{target_col}' not found in CSV")

    X = df.drop(columns=[target_col])
    y = df[target_col]

    val_split = config["data"].get("validation_split", 0.2)
    random_seed = config["training"].get("random_seed", 42)

    X_train, X_val, y_train, y_val = train_test_split(
        X, y,
        test_size=val_split,
        random_state=random_seed
    )

    logger.info(f"Loaded {len(X_train)} training samples, {len(X_val)} validation samples (Local CSV)")
    return X_train, X_val, y_train, y_val

def load_from_api(cfg):
    """
    API loader skeleton
    Actual implementation to fetch CSV/JSON from API later
    """
    url = cfg.get("api", {}).get("url", None)
    token_env = cfg.get("api", {}).get("token_env", None)
    if not url:
        raise ValueError("API URL not specified in config")

    logger.info(f"API loader called for {url} (not implemented yet)")
    # Example placeholder:
    # import requests, io
    # token = os.getenv(token_env)
    # response = requests.get(url, headers={"Authorization": f"Bearer {token}"})
    # df = pd.read_csv(io.StringIO(response.text))
    # X = df.drop(columns=[cfg["api"]["target_column"]])
    # y = df[cfg["api"]["target_column"]]
    # val_split = cfg["data"].get("validation_split", 0.2)
    # random_seed = cfg["training"].get("random_seed", 42)
    # X_train, X_val, y_train, y_val = train_test_split(
    #     X, y, test_size=val_split, random_state=random_seed
    # )
    # return X_train, X_val, y_train, y_val
    return None, None, None, None

# Placeholder cloud loaders (future)
def load_from_azure(config):
    logger.info("Azure loader not implemented yet, fallback to local")
    return load_from_local(config)

def load_from_aws(config):
    logger.info("AWS loader not implemented yet, fallback to local")
    return load_from_local(config)

def load_from_gcp(config):
    logger.info("GCP loader not implemented yet, fallback to local")
    return load_from_local(config)
