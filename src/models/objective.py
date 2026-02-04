from .search_space import build_model
from sklearn.model_selection import cross_val_score

def objective(trial, X, y, config):
    model = build_model(trial, config["automl"]["models"])
    scores = cross_val_score(
        model, X, y,
        cv=config["training"]["cv_folds"],
        scoring="f1"
    )
    return scores.mean()