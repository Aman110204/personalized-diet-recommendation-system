# ml/dataset.py

import random
import pandas as pd
import os

def generate_dataset(samples=500):
    data = []

    for _ in range(samples):
        age = random.randint(18, 60)
        height = random.randint(145, 190)   # cm
        weight = random.randint(40, 100)    # kg
        gender = random.choice([0, 1])      # 0 = female, 1 = male
        activity = random.choice([0, 1, 2]) # 0=low,1=medium,2=high

        bmi = weight / ((height / 100) ** 2)

        if bmi < 18.5:
            label = 2  # weight_gain
        elif bmi < 25:
            label = 1  # maintenance
        else:
            label = 0  # weight_loss

        data.append([
            age,
            height,
            weight,
            gender,
            activity,
            round(bmi, 2),
            label
        ])

    columns = [
        "age",
        "height_cm",
        "weight_kg",
        "gender",
        "activity_level",
        "bmi",
        "diet_label"
    ]

    return pd.DataFrame(data, columns=columns)


if __name__ == "__main__":
    # Ensure directory exists
    os.makedirs("data/raw", exist_ok=True)

    df = generate_dataset()
    df.to_csv("data/raw/diet_data.csv", index=False)

    print("Synthetic dataset generated successfully at data/raw/diet_data.csv")
