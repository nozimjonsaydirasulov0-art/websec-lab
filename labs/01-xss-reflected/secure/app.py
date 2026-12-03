"""01 — Reflected XSS (XAVFSIZ versiya).

Tuzatishlar:
  1. Jinja2 autoescape ishlaydi — |safe olib tashlandi, < > " ' & belgilar HTML entity'ga aylanadi.
  2. Content-Security-Policy sarlavhasi inline <script> ni bloklaydi (qo'shimcha himoya qatlami).
"""
import json
import urllib.error
import urllib.parse
import urllib.request

from flask import Flask, render_template_string, request

LAB_ID = "01-xss-reflected"
app = Flask(__name__)

PRODUCTS = ["Kali stiker", "Burp futbolka", "Wireshark krujka", "Nmap bloknot", "Metasploit kepka", "Hacker hoodie"]

PAGE = """<!doctype html>
<html lang="uz"><head><meta charset="utf-8"><title>CyberShop</title>
<style>
 body{font-family:system-ui,sans-serif;max-width:760px;margin:30px auto;padding:0 16px;background:#fafafa;color:#222}
 .badge{display:inline-block;padding:2px 8px;border-radius:99px;font-size:12px;background:#def7ec;color:#03543f}
 input{padding:8px;width:60%} button{padding:8px 14px} .box{background:#fff;border:1px solid #ddd;border-radius:8px;padding:14px;margin:14px 0}
 nav a{margin-right:14px}
</style></head><body>
<nav><a href="/">Do'kon</a><a href="/report">Adminga xabar berish</a> <span class="badge">XAVFSIZ versiya</span></nav>
<h1>CyberShop</h1>
{% block content %}{% endblock %}
</body></html>"""

SEARCH = PAGE.replace("{% block content %}{% endblock %}", """
<form action="/search"><input name="q" value="" placeholder="Mahsulot qidirish..."><button>Qidirish</button></form>
{% if q is not none %}
<div class="box">
  <!-- TUZATILDI: autoescape — matn HTML sifatida emas, oddiy matn sifatida chiqadi -->
  <p>Siz qidirdingiz: <b>{{ q }}</b></p>
  {% if results %}<ul>{% for r in results %}<li>{{ r }}</li>{% endfor %}</ul>
  {% else %}<p>Hech narsa topilmadi.</p>{% endif %}
</div>
{% endif %}
""")

REPORT = PAGE.replace("{% block content %}{% endblock %}", """
<div class="box">
  <p>Saytda muammo topdingizmi? Havolani yuboring — admin uni o'z brauzerida ochib ko'radi.</p>
  <form method="post"><input name="url" placeholder="http://127.0.0.1:8001/search?q=..." style="width:80%">
  <button>Yuborish</button></form>
  {% if msg %}<p><b>{{ msg }}</b></p>{% endif %}
</div>
""")


def to_path(url: str) -> str:
    """To'liq URL yoki yo'lni '/search?q=...' ko'rinishiga keltiradi."""
    url = url.strip()
    if url.startswith("http://") or url.startswith("https://"):
        p = urllib.parse.urlsplit(url)
        url = p.path or "/"
        if p.query:
            url += "?" + p.query
    return url


def send_to_bot(path: str) -> str:
    data = json.dumps({"lab": LAB_ID, "path": path}).encode()
    req = urllib.request.Request("http://bot:5000/visit", data=data, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=5) as r:
            json.load(r)
        return "Rahmat! Admin bir necha soniya ichida havolani ochadi."
    except urllib.error.HTTPError as e:
        return "Bot rad etdi: " + json.load(e).get("error", str(e))
    except OSError:
        return "Admin bot ishlamayapti. ./lab.sh start 01 bilan qayta ishga tushiring."


@app.after_request
def security_headers(resp):
    resp.headers["Content-Security-Policy"] = "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; object-src 'none'"
    resp.headers["X-Content-Type-Options"] = "nosniff"
    return resp


@app.route("/")
def index():
    return render_template_string(SEARCH, q=None, results=[])


@app.route("/search")
def search():
    q = request.args.get("q", "")
    results = [p for p in PRODUCTS if q.lower() in p.lower()]
    return render_template_string(SEARCH, q=q, results=results)


@app.route("/report", methods=["GET", "POST"])
def report():
    msg = None
    if request.method == "POST":
        path = to_path(request.form.get("url", ""))
        msg = send_to_bot(path) if path.startswith("/") else "Havola noto'g'ri."
    return render_template_string(REPORT, msg=msg)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, threaded=True)
