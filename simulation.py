
import random
import threading
import time
from datetime import datetime
from collections import deque

from ai_model import predict_irrigation


class SmartIrrigation:
    def __init__(self):
        self.lock = threading.Lock()

        self.data = {
            "soil_moisture": 45.0,
            "temperature": 28.0,
            "air_humidity": 65.0,
            "pump": False,
            "servo": 0,
            "led": False,
            "mode": "AUTO",
            "water_usage": 0.0,
            "plant_condition": "NORMAL",
            "ai": {
                "decision": "OPTIMAL",
                "confidence": 0,
                "reason": "Menunggu analisis AI."
            },
            "system_status": "RUNNING",
            "lcd": "Smart Irrigation"
        }

        self.history = deque(maxlen=30)
        self.activity_log = deque(maxlen=30)

        self.running = False
        self.thread = None

        self.add_log("Sistem Smart Irrigation dimulai.")

    def add_log(self, message):
        self.activity_log.appendleft({
            "time": datetime.now().strftime("%H:%M:%S"),
            "message": message
        })

    def start(self):
        if self.running:
            return

        self.running = True
        self.thread = threading.Thread(
            target=self.run,
            daemon=True
        )
        self.thread.start()

    def run(self):
        while self.running:
            self.update_simulation()
            time.sleep(2)

    def update_simulation(self):
        with self.lock:
            # Simulasi perubahan sensor lingkungan
            self.data["temperature"] = round(
                max(20, min(40,
                    self.data["temperature"] + random.uniform(-0.3, 0.3)
                )), 1
            )

            self.data["air_humidity"] = round(
                max(25, min(95,
                    self.data["air_humidity"] + random.uniform(-1.0, 1.0)
                )), 1
            )

            # Perubahan kelembapan tanah
            if self.data["pump"]:
                self.data["soil_moisture"] += random.uniform(1.0, 2.5)
                self.data["water_usage"] += 0.15
            else:
                self.data["soil_moisture"] -= random.uniform(0.1, 0.5)

            self.data["soil_moisture"] = round(
                max(10, min(100, self.data["soil_moisture"])), 1
            )

            # Analisis AI
            ai_result = predict_irrigation(
                self.data["soil_moisture"],
                self.data["temperature"],
                self.data["air_humidity"]
            )

            self.data["ai"] = ai_result

            # Kendali otomatis hanya aktif dalam mode AUTO
            if self.data["mode"] == "AUTO":
                if ai_result["decision"] == "NEED WATER":
                    self.set_pump_internal(True)
                else:
                    self.set_pump_internal(False)

            # Kondisi tanaman
            if self.data["soil_moisture"] <= 35:
                self.data["plant_condition"] = "NEEDS WATER"
            elif self.data["soil_moisture"] >= 65:
                self.data["plant_condition"] = "HEALTHY"
            else:
                self.data["plant_condition"] = "NORMAL"

            # Tampilan LCD simulasi
            self.data["lcd"] = (
                f"Soil: {self.data['soil_moisture']}% | "
                f"Pump: {'ON' if self.data['pump'] else 'OFF'}"
            )

            # Riwayat sensor
            self.history.append({
                "time": datetime.now().strftime("%H:%M:%S"),
                "soil_moisture": self.data["soil_moisture"],
                "temperature": self.data["temperature"],
                "air_humidity": self.data["air_humidity"]
            })

    def set_pump_internal(self, status):
        status = bool(status)

        if self.data["pump"] != status:
            self.data["pump"] = status
            self.data["servo"] = 90 if status else 0
            self.data["led"] = status

            self.add_log(
                "Pompa air AKTIF." if status
                else "Pompa air DIMATIKAN."
            )

    def set_mode(self, mode):
        if mode not in ["AUTO", "MANUAL"]:
            return False

        with self.lock:
            self.data["mode"] = mode
            self.add_log(f"Mode sistem diubah menjadi {mode}.")

        return True

    def control_pump(self, status):
        with self.lock:
            if self.data["mode"] != "MANUAL":
                return False

            self.set_pump_internal(status)
            return True

    def get_state(self):
        with self.lock:
            return {
                **self.data,
                "history": list(self.history),
                "activity_log": list(self.activity_log)
            }


# Satu instance untuk digunakan oleh website
irrigation = SmartIrrigation()
