"""02 — Stored XSS (XAVFSIZ versiya).

Tuzatishlar:
  1. "Qora ro'yxat" filtri olib tashlandi — u hech qachon to'liq bo'lmaydi.
  2. Chiqishda kodlash (output encoding): Jinja2 autoescape, |safe yo'q.
  3. Content-Security-Policy inline skript va hodisa atributlarini (onerror=...) bloklaydi.
  4. Cookie'ga HttpOnly qo'yish ham yordam beradi (JS uni o'qiy olmaydi) — real ilovalarda shart.
"""
import json
import threading
import urllib.error
import urllib.request

from flask import Flask, redirect, render_template_string, request

LAB_ID = "02-xss-stored"
app = Flask(__name__)

_lock = threading.Lock()
COMMENTS = [{"name": "Admin", "text": "Mehmonlar kitobiga xush kelibsiz! Fikringizni qoldiring."}]
MAX_COMMENTS = 200


PAGE = """<!doctype html>
<html lang="uz"><head><meta charset="utf-8"><title>Mehmonlar kitobi</title>
<style>
 body{font-family:system-ui,sans-serif;max-width:760px;margin:30px auto;padding:0 16px;background:#fafafa;color:#222}
 .badge{display:inline-block;padding:2px 8px;border-radius:99px;font-size:12px;background:#def7ec;color:#03543f}
 .c{background:#fff;border:1px solid #ddd;border-radius:8px;padding:10px 14px;margin:10px 0}
 input,textarea{width:100%;padding:8px;box-sizing:border-box;margin-bottom:8px} button{padding:8px 14px}
</style></head><body>
<p><span class="badge">XAVFSIZ versiya</span></p>
<h1>Mehmonlar kitobi</h1>
<form method="post" action="/guestbook">
  <input name="name" placeholder="Ismingiz" maxlength="60" required>
  <textarea name="text" rows="3" placeholder="Izohingiz" maxlength="2000" required></textarea>
  <button>Qoldirish</button>
</form>
<form method="post" action="/report" style="margin-top:8px">
  <button>Adminni chaqirish (u kitobni ko'rib chiqadi)</button> {% if msg %}<b>{{ msg }}</b>{% endif %}
</form>
<h2>Izohlar ({{ comments|length }})</h2>
{% for c in comments %}
<div class="c">
  <b>{{ c.name }}</b>
  <!-- TUZATILDI: autoescape -->
  <div>{{ c.text }}</div>
</div>
{% endfor %}
</body></html>"""


def send_to_bot(path: str) -> str:
    data = json.dumps({"lab": LAB_ID, "path": path}).encode()
    req = urllib.request.Request("http://bot:5000/visit", data=data, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=5):
            pass
        return "Admin bir necha soniya ichida kitobni ochadi."
    except (urllib.error.URLError, OSError):
        return "Admin bot ishlamayapti. ./lab.sh start 02 bilan qayta ishga tushiring."


@app.after_request
def security_headers(resp):
    resp.headers["Content-Security-Policy"] = (
        "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; object-src 'none'"
    )
    resp.headers["X-Content-Type-Options"] = "nosniff"
    return resp


@app.route("/")
def index():
    return redirect("/guestbook")


@app.route("/guestbook", methods=["GET", "POST"])
def guestbook():
    if request.method == "POST":
        name = request.form.get("name", "")[:60] or "Anonim"
        text = request.form.get("text", "")[:2000]  # kirishda "tozalash" emas, chiqishda kodlash
        with _lock:
            COMMENTS.append({"name": name, "text": text})
            if len(COMMENTS) > MAX_COMMENTS:  # eng eski izohlarni o'chirish (admin izohidan tashqari)
                del COMMENTS[1:1 + len(COMMENTS) - MAX_COMMENTS]
        return redirect("/guestbook")
    return render_template_string(PAGE, comments=COMMENTS, msg=request.args.get("msg"))


@app.route("/report", methods=["POST"])
def report():
    msg = send_to_bot("/guestbook")
    return render_template_string(PAGE, comments=COMMENTS, msg=msg)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, threaded=True)
