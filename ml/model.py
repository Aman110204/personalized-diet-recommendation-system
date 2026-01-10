# ml/model.py

from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Dense
from tensorflow.keras.optimizers import Adam


def build_model(input_dim, num_classes):
    """
    Builds and returns a simple feedforward neural network
    """

    model = Sequential()

    model.add(Dense(32, activation="relu", input_shape=(input_dim,)))
    model.add(Dense(16, activation="relu"))
    model.add(Dense(num_classes, activation="softmax"))

    model.compile(
        optimizer=Adam(learning_rate=0.001),
        loss="sparse_categorical_crossentropy",
        metrics=["accuracy"]
    )

    return model
