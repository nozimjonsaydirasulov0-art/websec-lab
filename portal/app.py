"""WebSec Lab portali: labs ro'yxati, vazifalar, maslahatlar, flag tekshirish va collector."""
import hashlib
import hmac
import json
import os
import socket
import threading
import time
import urllib.error
import urllib.request
from collections import deque

import markdown
from flask import Flask, abort, flash, redirect, render_template, request, url_for

BASE = os.path.dirname(os.path.abspath(__file__))
LABS_DIR = os.environ.get("LABS_DIR", "/labs")
DATA_FILE = os.environ.get("DATA_FILE", "/data/progress.json")
FLAG_SEED = os.environ.get("FLAG_SEED", "change-me")
STUDENT = os.environ.get("STUDENT", "talaba")

with open(os.path.join(BASE, "labs.json"), encoding="utf-8") as f:
    LABS = json.load(f)
LAB_BY_ID = {lab["id"]: lab for lab in LABS}

app = Flask(__name__)
app.secret_key = hashlib.sha256(("portal:" + FLAG_SEED).encode()).hexdigest()

_lock = threading.Lock()
COLLECTED = deque(maxlen=200)


def make_flag(lab_id: str) -> str:
    digest = hmac.new(FLAG_SEED.encode(), lab_id.encode(), hashlib.sha256).hexdigest()
    return "FLAG{" + digest[:20] + "}"


def load_progress() -> dict:
    try:
        with open(DATA_FILE, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def save_progress(data: dict) -> None:
    os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)
    tmp = DATA_FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    os.replace(tmp, DATA_FILE)


def is_up(service: str) -> bool:
    try:
        with socket.create_connection((service, 5000), timeout=0.4):
            return True
    except OSError:
        return False


def read_md(lab_id: str, name: str) -> str:
    path = os.path.join(LABS_DIR, lab_id, name)
    try:
        with open(path, encoding="utf-8") as f:
            text = f.read()
    except OSError:
        return ""
    return markdown.markdown(text, extensions=["fenced_code", "tables"])


def read_hints(lab_id: str) -> list:
    """hints.md ni '## ' sarlavhalari bo'yicha alohida maslahatlarga ajratadi."""
    path = os.path.join(LABS_DIR, lab_id, "hints.md")
    try:
        with open(path, encoding="utf-8") as f:
            text = f.read()
    except OSError:
        return []
    hints = []
    for chunk in text.split("\n## ")[1:]:
        title, _, body = chunk.partition("\n")
        hints.append({"title": title.strip(), "html": markdown.markdown(body, extensions=["fenced_code"])})
    return hints


@app.route("/")
def index():
    progress = load_progress()
    labs = [dict(lab, up=is_up(lab["service"]), solved=lab["id"] in progress) for lab in LABS]
    solved = sum(1 for lab in labs if lab["solved"])
    return render_template("index.html", labs=labs, solved=solved, total=len(labs), student=STUDENT)


@app.route("/lab/<lab_id>")
def lab_page(lab_id):
    lab = LAB_BY_ID.get(lab_id) or abort(404)
    progress = load_progress()
    return render_template(
        "lab.html",
        lab=lab,
        up=is_up(lab["service"]),
        solved=lab_id in progress,
        readme=read_md(lab_id, "README.md"),
        hints=read_hints(lab_id),
    )


@app.route("/submit/<lab_id>", methods=["POST"])
def submit(lab_id):
    lab = LAB_BY_ID.get(lab_id) or abort(404)
    given = request.form.get("flag", "").strip()
    if hmac.compare_digest(given.encode(), make_flag(lab_id).encode()):
        with _lock:
            progress = load_progress()
            progress.setdefault(lab_id, time.strftime("%Y-%m-%d %H:%M:%S"))
            save_progress(progress)
        flash("To'g'ri! Lab yechildi. Endi ./lab.sh secure " + lab["id"][:2] + " bilan xavfsiz versiyani sinab ko'ring.", "ok")
    else:
        flash("Noto'g'ri flag. Yana urinib ko'ring.", "err")
    return redirect(url_for("lab_page", lab_id=lab_id))


# ---------- Collector: XSS payload'lari ma'lumot yuboradigan joy ----------
# Bot ichki tarmoqda http://portal:5000/c?... manziliga so'rov yuboradi,
# talaba esa natijani http://127.0.0.1:8000/collector sahifasida ko'radi.
@app.route("/c", methods=["GET", "POST"])
@app.route("/c/<path:sub>", methods=["GET", "POST"])
def collect(sub=""):
    COLLECTED.appendleft(
        {
            "time": time.strftime("%H:%M:%S"),
            "method": request.method,
            "path": request.full_path.rstrip("?"),
            "remote": request.remote_addr,
            "ua": request.headers.get("User-Agent", "")[:200],
            "body": request.get_data(as_text=True)[:2000],
        }
    )
    resp = app.response_class("ok", mimetype="text/plain")
    resp.headers["Access-Control-Allow-Origin"] = "*"
    return resp


@app.route("/collector")
def collector():
    return render_template("collector.html", items=list(COLLECTED))


@app.route("/collector/clear", methods=["POST"])
def collector_clear():
    COLLECTED.clear()
    return redirect(url_for("collector"))


# ---------- Exploit server: CSRF hujum sahifasini joylash ----------
# Talaba HTML yozadi, u http://portal:5000/exploit da (bot uchun) va
# http://127.0.0.1:8000/exploit da (o'zi uchun) ko'rinadi. Bu "hujumchining sayti".
EXPLOIT_FILE = os.path.join(os.path.dirname(DATA_FILE), "exploit.html")
EXPLOIT_DEFAULT = """<!doctype html>
<html>
<body>
  <h1>Bepul kurs sertifikati!</h1>
  <!-- Bu yerga CSRF payload'ingizni yozing.
       Admin bot ichki tarmoqda: lab manzili http://csrf:5000 -->
</body>
</html>
"""
BOT_LABS = {"07-csrf"}


def load_exploit() -> str:
    try:
        with open(EXPLOIT_FILE, encoding="utf-8") as f:
            return f.read()
    except OSError:
        return EXPLOIT_DEFAULT


def send_to_bot(payload: dict) -> str:
    req = urllib.request.Request(
        "http://bot:5000/visit", data=json.dumps(payload).encode(), headers={"Content-Type": "application/json"}
    )
    try:
        with urllib.request.urlopen(req, timeout=5):
            pass
        return "Admin bir necha soniya ichida sahifangizni ochadi. Natijani labda tekshiring."
    except urllib.error.HTTPError as e:
        return "Bot rad etdi: HTTP " + str(e.code)
    except OSError:
        return "Admin bot ishlamayapti. Avval labni ishga tushiring: ./lab.sh start 07"


@app.route("/exploit")
def exploit():
    resp = app.response_class(load_exploit(), mimetype="text/html")
    resp.headers["Cache-Control"] = "no-store"
    return resp


@app.route("/exploit/edit", methods=["GET", "POST"])
def exploit_edit():
    if request.method == "POST":
        html = request.form.get("html", "")[:50000]
        os.makedirs(os.path.dirname(EXPLOIT_FILE), exist_ok=True)
        with open(EXPLOIT_FILE, "w", encoding="utf-8") as f:
            f.write(html)
        if request.form.get("action") == "deliver":
            lab = request.form.get("lab", "07-csrf")
            if lab in BOT_LABS:
                flash(send_to_bot({"lab": lab, "url": "http://portal:5000/exploit"}), "ok")
        else:
            flash("Saqlandi.", "ok")
        return redirect(url_for("exploit_edit"))
    return render_template("exploit.html", html=load_exploit(), labs=sorted(BOT_LABS))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, threaded=True)
