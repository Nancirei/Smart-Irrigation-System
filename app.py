
from flask import Flask, render_template, jsonify, request
from simulation import irrigation

app = Flask(__name__)

# Memulai simulasi sensor otomatis
irrigation.start()


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/state", methods=["GET"])
def get_state():
    return jsonify(irrigation.get_state())


@app.route("/api/mode", methods=["POST"])
def change_mode():
    data = request.get_json(silent=True) or {}
    mode = data.get("mode", "").upper()

    success = irrigation.set_mode(mode)

    if not success:
        return jsonify({
            "success": False,
            "message": "Mode tidak valid."
        }), 400

    return jsonify({
        "success": True,
        "message": f"Mode berhasil diubah menjadi {mode}."
    })


@app.route("/api/pump", methods=["POST"])
def control_pump():
    data = request.get_json(silent=True) or {}
    status = data.get("status")

    if not isinstance(status, bool):
        return jsonify({
            "success": False,
            "message": "Status pompa harus true atau false."
        }), 400

    success = irrigation.control_pump(status)

    if not success:
        return jsonify({
            "success": False,
            "message": "Kontrol manual hanya tersedia pada mode MANUAL."
        }), 400

    return jsonify({
        "success": True,
        "message": "Perintah pompa berhasil dijalankan."
    })


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=5000,
        debug=False,
        threaded=True
    )
