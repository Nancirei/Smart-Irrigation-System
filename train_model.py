
import os
import numpy as np
import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import accuracy_score, classification_report

# Membuat folder jika belum tersedia
os.makedirs("dataset", exist_ok=True)
os.makedirs("models", exist_ok=True)

# Membuat dataset simulasi
np.random.seed(42)

jumlah_data = 1500

soil = np.random.randint(10, 101, jumlah_data)
temperature = np.random.randint(18, 41, jumlah_data)
humidity = np.random.randint(20, 96, jumlah_data)

decisions = []

for s, t, h in zip(soil, temperature, humidity):

    if s <= 35 or (s <= 50 and t >= 32 and h <= 45):
        decisions.append("NEED WATER")

    elif s >= 88:
        decisions.append("SUFFICIENT")

    else:
        decisions.append("OPTIMAL")

# Menyimpan dataset
data = pd.DataFrame({
    "soil_moisture": soil,
    "temperature": temperature,
    "air_humidity": humidity,
    "decision": decisions
})

data.to_csv("dataset/irrigation_data.csv", index=False)

# Memisahkan fitur dan target
X = data[[
    "soil_moisture",
    "temperature",
    "air_humidity"
]]

y = data["decision"]

# Membagi data training dan testing
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

# Membuat model Decision Tree
model = DecisionTreeClassifier(
    max_depth=5,
    random_state=42
)

# Melatih model
model.fit(X_train, y_train)

# Menguji model
predictions = model.predict(X_test)
accuracy = accuracy_score(y_test, predictions)

# Menyimpan model AI
joblib.dump(model, "models/irrigation_model.pkl")

print("===================================")
print(" SMART IRRIGATION - AI TRAINING")
print("===================================")
print("Jumlah dataset :", len(data))
print("Data training  :", len(X_train))
print("Data testing   :", len(X_test))
print("Akurasi model  :", round(accuracy * 100, 2), "%")
print("\nLaporan klasifikasi:")
print(classification_report(y_test, predictions))
print("Model berhasil disimpan!")
print("Lokasi: models/irrigation_model.pkl")
