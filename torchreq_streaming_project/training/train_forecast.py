# torchreq_streaming_project/training/train_forecast.py

import numpy as np
import json
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense
from tensorflow.keras.callbacks import ModelCheckpoint
import os

def load_data(file_path: str):
    with open(file_path, "r") as f:
        raw = json.load(f)
    X, y = [], []
    for item in raw.get("samples", []):  # Adjust key based on your format
        vec = item["embedding"]
        target = item["score"]  # This should be what we want to forecast
        X.append(vec[:-1])
        y.append(vec[-1])
    return np.array(X), np.array(y)

def train_forecast(input_path: str, output_dir: str = "models/"):
    os.makedirs(output_dir, exist_ok=True)

    X, y = load_data(input_path)
    X = X.reshape((X.shape[0], 1, X.shape[1]))  # LSTM expects 3D

    model = Sequential([
        LSTM(64, input_shape=(1, X.shape[2])),
        Dense(1)
    ])
    model.compile(optimizer="adam", loss="mse")

    checkpoint = ModelCheckpoint(
        os.path.join(output_dir, "lstm_model.keras"),
        save_best_only=True
    )

    model.fit(X, y, epochs=10, batch_size=8, callbacks=[checkpoint])
    print("Training complete. Model saved.")

if __name__ == "__main__":
    train_forecast("cleaned_data/forecast_ready.json", "models/")
