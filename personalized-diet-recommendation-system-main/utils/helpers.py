# utils/helpers.py

# Diet label mapping used across the project
DIET_LABELS = {
    0: "weight_loss",
    1: "maintenance",
    2: "weight_gain"
}

# Reverse mapping (useful for training output)
DIET_LABELS_REVERSE = {v: k for k, v in DIET_LABELS.items()}
