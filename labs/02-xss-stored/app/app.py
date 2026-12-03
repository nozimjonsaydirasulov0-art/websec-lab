"""02 — Stored XSS (ZAIF versiya).

Mehmonlar kitobi izohlarni saqlaydi va hammaga ko'rsatadi.
Dasturchi "himoya" sifatida <script> tegini o'chiruvchi filtr yozgan — lekin u yetarli emas.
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


def weak_filter(text: str) -> str:
    # ZAIFLIK: faqat aynan "<script>" va "</script>" ni bir marta o'chiradi.
    # Katta-kichik harflar, boshqa teglar (img, svg ...) va hodisa atributlari hisobga olinmagan.
    return text.replace("<script>", "").replace("</script>", "")


PAGE = """<!doctype html>
<html lang="uz"><head><meta charset="utf-8"><title>Mehmonlar kitobi</title>
<style>
 body{font-family:system-ui,sans-serif;max-width:760px;margin:30px auto;padding:0 16px;background:#fafafa;color:#222}
 .badge{display:inline-block;padding:2px 8px;border-radius:99px;font-size:12px;background:#fde2e2;color:#9b1c1c}
 .c{background:#fff;border:1px solid #ddd;border-radius:8px;padding:10px 14px;margin:10px 0}
 input,textarea{width:100%;padding:8px;box-sizing:border-box;margin-bottom:8px} button{padding:8px 14px}
</style></head><body>
<p><span class="badge">ZAIF versiya</span></p>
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
  <!-- ZAIFLIK: izoh |safe bilan chiqariladi -->
  <div>{{ c.text | safe }}</div>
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


@app.route("/")
def index():
    return redirect("/guestbook")


@app.route("/guestbook", methods=["GET", "POST"])
def guestbook():
    if request.method == "POST":
        name = request.form.get("name", "")[:60] or "Anonim"
        text = weak_filter(request.form.get("text", "")[:2000])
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
