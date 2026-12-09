
import os
import joblib
import pandas as pd

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "models", "irrigation_model.pkl")


def load_model():
    if not os.path.exists(MODEL_PATH):
        raise FileNotFoundError(
            "Model AI belum tersedia. Jalankan python train_model.py terlebih dahulu."
        )

    return joblib.load(MODEL_PATH)


# Model hanya dimuat satu kali
model = load_model()


def predict_irrigation(soil_moisture, temperature, air_humidity):
    input_data = pd.DataFrame([{
        "soil_moisture": soil_moisture,
        "temperature": temperature,
        "air_humidity": air_humidity
    }])

    prediction = model.predict(input_data)[0]
    probabilities = model.predict_proba(input_data)[0]

    confidence = float(round(max(probabilities) * 100, 2))

    reasons = {
        "NEED WATER": (
            f"Kelembapan tanah {soil_moisture}% menunjukkan "
            "tanaman membutuhkan tambahan air menurut model."
        ),
        "OPTIMAL": (
            f"Kondisi tanah {soil_moisture}% diprediksi berada "
            "dalam kondisi optimal."
        ),
        "SUFFICIENT": (
            f"Kelembapan tanah {soil_moisture}% menunjukkan "
            "persediaan air sudah mencukupi."
        )
    }

    return {
        "decision": str(prediction),
        "confidence": confidence,
        "reason": reasons[str(prediction)]
    }
