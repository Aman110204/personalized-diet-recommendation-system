# ml/preprocess.py

import os
import joblib
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

RAW_DATA_PATH = "data/raw/diet_data.csv"
PROCESSED_DATA_PATH = "data/processed/processed_data.npz"
SCALER_PATH = "models/feature_scaler.joblib"


def preprocess_data():
    # Load dataset
    df = pd.read_csv(RAW_DATA_PATH)

    # Features and label
    X = df.drop("diet_label", axis=1).values
    y = df["diet_label"].values

    # Feature scaling
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    # Train-test split
    X_train, X_test, y_train, y_test = train_test_split(
        X_scaled,
        y,
        test_size=0.2,
        random_state=42,
        stratify=y,
    )

    # Ensure processed directory exists
    os.makedirs("data/processed", exist_ok=True)

    # Save processed data
    np.savez(
        PROCESSED_DATA_PATH,
        X_train=X_train,
        X_test=X_test,
        y_train=y_train,
        y_test=y_test
    )

    os.makedirs("models", exist_ok=True)
    joblib.dump(scaler, SCALER_PATH)

    print("Preprocessing completed.")
    print(f"Processed data saved at {PROCESSED_DATA_PATH}")
    print(f"Scaler saved at {SCALER_PATH}")


if __name__ == "__main__":
    preprocess_data()
