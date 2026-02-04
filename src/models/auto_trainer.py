"""
Auto Training Module
Automatic hyperparameter tuning using Optuna
"""

import optuna
from sklearn.model_selection import cross_val_score
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression  
from xgboost import XGBClassifier
from dvclive import DVCLiveCallback

from .objective import objective


def run_auto_training(X, y, config):
    """
    Run automatic hyperparameter tuning
    
    Args:
        X: Training features
        y: Training target
        config: Configuration dictionary
    
    Returns:
        Best trial from Optuna study
    """
    # ✅ FIXED: Moved code into function (was at module level)
    model = XGBClassifier(
        n_estimators=100,
        early_stopping_rounds=5,
        eval_metric=["merror", "mlogloss"],
        callbacks=[DVCLiveCallback()]
    )

    model.fit(
        X,
        y,
        eval_set=[(X, y)]  # Note: Use proper test set
    )
    
    # Create Optuna study
    study = optuna.create_study(direction="maximize")
    study.optimize(
        lambda trial: objective(trial, X, y, config),
        n_trials=config["training"]["n_trials"]
    )
    
    return study.best_trial, model