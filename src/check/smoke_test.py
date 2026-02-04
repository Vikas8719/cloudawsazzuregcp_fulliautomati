"""
SRC Smoke Test
Run with:
python -m src.check.smoke_test
"""

print("\n🚀 Running FULL SRC smoke test...\n")

# ---------------- CONFIG ----------------
from src.utils.config import load_config
config = load_config("configs/model_config.yaml")
print("✅ Config loading OK")

# ---------------- DATA ------------------
from src.data.load_data import load_training_data
Xtr, Xv, ytr, yv = load_training_data(config)
print(f"✅ Data OK | Train={Xtr.shape}, Val={Xv.shape}")

# ---------------- FEATURES --------------
from src.features.build_features import build_features, load_transformers

Xt = build_features(Xtr.head(), fit=True)
Xv2 = build_features(Xv.head(), fit=False)

assert load_transformers() is True
print("✅ Feature pipeline OK")

# ---------------- MODELS ----------------
from src.models.search_space import build_model
from src.models.objective import objective
import optuna

study = optuna.create_study(direction="maximize")
trial = study.ask()

model = build_model(trial, config["automl"]["models"])
print(f"✅ Model search space OK ({type(model).__name__})")

model = build_model(trial, config["automl"]["models"])
print(f"✅ Model search space OK ({type(model).__name__})")

# ---------------- TRAIN (NO MLFLOW) -----
from src.models import train as train_module

assert hasattr(train_module, "train_model")
assert hasattr(train_module, "train_sklearn_model")

print("✅ Training module loaded (entrypoints OK)")
print("\n🎉 FULL SRC smoke test PASSED!\n")