# ml/train.py

import numpy as np
import os
import sys

# Add project root to PYTHONPATH
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from ml.model import build_model

PROCESSED_DATA_PATH = "data/processed/processed_data.npz"
MODEL_SAVE_PATH = "models/diet_model.h5"


def train_model():
    data = np.load(PROCESSED_DATA_PATH)

    X_train = data["X_train"]
    X_test = data["X_test"]
    y_train = data["y_train"]
    y_test = data["y_test"]

    model = build_model(
        input_dim=X_train.shape[1],
        num_classes=3
    )

    model.fit(
        X_train,
        y_train,
        epochs=30,
        batch_size=16,
        validation_data=(X_test, y_test),
        verbose=1
    )

    os.makedirs("models", exist_ok=True)
    model.save(MODEL_SAVE_PATH)

    print(f"Model trained and saved at {MODEL_SAVE_PATH}")


if __name__ == "__main__":
    train_model()
