"""08-ssrf uchun ichki xizmat. Faqat ichki Docker tarmog'ida — Kali'dan to'g'ridan-to'g'ri ochilmaydi."""
import hashlib
import hmac
import os

from flask import Flask, jsonify

LAB_ID = "08-ssrf"
app = Flask(__name__)


def make_flag(lab_id: str) -> str:
    if os.environ.get("FLAG"):  # lab.sh har bir labga faqat o'z flagini beradi (seed emas)
        return os.environ["FLAG"]
    seed = os.environ.get("FLAG_SEED", "change-me").encode()
    return "FLAG{" + hmac.new(seed, lab_id.encode(), hashlib.sha256).hexdigest()[:20] + "}"


@app.route("/")
def index():
    return jsonify(service="internal-api", version="1.4.2", endpoints=["/health", "/admin/config"])


@app.route("/health")
def health():
    return jsonify(status="ok")


@app.route("/admin/config")
def config():
    # "Tashqaridan yopiq, demak autentifikatsiya shart emas" — xavfli taxmin
    return jsonify(db_host="db.internal", debug=False, secret_flag=make_flag(LAB_ID))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, threaded=True)
