"""08 — SSRF: Server-Side Request Forgery (ZAIF versiya).

"Havola ko'rinishi" (link preview) xizmati foydalanuvchi bergan URL'ni SERVER tomonidan yuklab oladi.
Server ichki tarmoqqa kira oladi, foydalanuvchi esa yo'q — SSRF aynan shu farqdan foydalanadi.
"""
import re
import urllib.request

from flask import Flask, render_template_string, request

app = Flask(__name__)

PAGE = """<!doctype html>
<html lang="uz"><head><meta charset="utf-8"><title>LinkPeek</title>
<style>
 body{font-family:system-ui,sans-serif;max-width:760px;margin:40px auto;padding:0 16px;background:#fafafa;color:#222}
 .badge{display:inline-block;padding:2px 8px;border-radius:99px;font-size:12px;background:#fde2e2;color:#9b1c1c}
 .box{background:#fff;border:1px solid #ddd;border-radius:8px;padding:16px;margin:14px 0}
 input{width:75%;padding:8px} button{padding:8px 14px} .err{color:#b00}
 pre{background:#f3f3f3;padding:12px;border-radius:6px;white-space:pre-wrap;word-break:break-all;max-height:400px;overflow:auto}
</style></head><body>
<!-- DevOps eslatma: monitoring uchun ichki API http://internal-api:5000 da ishlaydi (tashqaridan yopiq) -->
<p><span class="badge">ZAIF versiya</span></p>
<h1>LinkPeek — havola ko'rinishi</h1>
<div class="box">
  <form method="post"><input name="url" placeholder="https://example.com" value="{{ url }}"><button>Ko'rish</button></form>
</div>
{% if error %}<div class="box err">{{ error }}</div>{% endif %}
{% if body is not none %}
<div class="box">
  <b>Sarlavha:</b> {{ title or "(yo'q)" }}<br><b>Status:</b> {{ status }}
  <pre>{{ body }}</pre>
</div>
{% endif %}
</body></html>"""


def fetch(url: str):
    # ZAIFLIK: URL hech qanday tekshiruvsiz yuklanadi — ichki manzillar, localhost, file:// ham
    with urllib.request.urlopen(url, timeout=5) as r:
        return r.status, r.read(20000).decode("utf-8", "replace")


@app.route("/", methods=["GET", "POST"])
def index():
    url, body, title, status, error = "", None, None, None, None
    if request.method == "POST":
        url = request.form.get("url", "").strip()
        try:
            status, body = fetch(url)
            m = re.search(r"<title>(.*?)</title>", body, re.I | re.S)
            title = m.group(1).strip() if m else None
        except Exception as exc:  # o'quv maqsadida xato matni ko'rsatiladi
            error = f"Yuklab bo'lmadi: {exc}"
    return render_template_string(PAGE, url=url, body=body, title=title, status=status, error=error)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, threaded=True)
