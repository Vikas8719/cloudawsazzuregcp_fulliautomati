"""
Search Space Module
Define hyperparameter search space for Optuna
"""

from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression

def build_model(trial, allowed_models):
    """
    Build model with suggested hyperparameters
    
    Args:
        trial: Optuna trial object
        allowed_models: List of allowed model names
    
    Returns:
        Configured model instance
    
    Raises:
        ValueError: If model name not in allowed_models
    """
    model_name = trial.suggest_categorical(
        "model", allowed_models
    )

    if model_name == "random_forest":
        return RandomForestClassifier(
            n_estimators=trial.suggest_int("n_estimators", 50, 500),
            max_depth=trial.suggest_int("max_depth", 3, 30),
        )

    elif model_name == "logistic_regression":
        return LogisticRegression(
            C=trial.suggest_float("C", 0.01, 10.0),
            max_iter=1000
        )
    elif model_name == "xgboost":
        from xgboost import XGBClassifier
        return XGBClassifier(
        n_estimators=trial.suggest_int("n_estimators", 50, 300),
        max_depth=trial.suggest_int("max_depth", 3, 10),
        learning_rate=trial.suggest_float("learning_rate", 0.01, 0.3)
    )

    
    # ✅ FIXED: Added else clause for error handling
    else:
        raise ValueError(f"Unknown model: {model_name}. Allowed: {allowed_models}")