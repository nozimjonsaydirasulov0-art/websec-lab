"""08 — SSRF: Server-Side Request Forgery (XAVFSIZ versiya).

Tuzatishlar:
  1. Faqat http/https sxemalari (file://, gopher:// va boshqalar rad etiladi).
  2. Host nomi IP'ga aylantiriladi va BARCHA manzillar tekshiriladi: ichki (private), loopback,
     link-local (169.254.x.x — bulut metadata) va boshqa global bo'lmagan manzillar taqiqlanadi.
  3. Redirect'larga amal qilinmaydi: aks holda tashqi sayt ichki manzilga yo'naltirib yuborishi mumkin.
  4. Xato tafsilotlari foydalanuvchiga ko'rsatilmaydi.
  Eslatma: to'liq himoya uchun tekshirilgan IP'ning o'ziga ulanish kerak (DNS rebinding hujumi),
  shuningdek tarmoq darajasida ham chiqish (egress) cheklanishi kerak.
"""
import ipaddress
import re
import socket
import urllib.error
import urllib.parse
import urllib.request

from flask import Flask, render_template_string, request

app = Flask(__name__)

PAGE = """<!doctype html>
<html lang="uz"><head><meta charset="utf-8"><title>LinkPeek</title>
<style>
 body{font-family:system-ui,sans-serif;max-width:760px;margin:40px auto;padding:0 16px;background:#fafafa;color:#222}
 .badge{display:inline-block;padding:2px 8px;border-radius:99px;font-size:12px;background:#def7ec;color:#03543f}
 .box{background:#fff;border:1px solid #ddd;border-radius:8px;padding:16px;margin:14px 0}
 input{width:75%;padding:8px} button{padding:8px 14px} .err{color:#b00}
 pre{background:#f3f3f3;padding:12px;border-radius:6px;white-space:pre-wrap;word-break:break-all;max-height:400px;overflow:auto}
</style></head><body>
<p><span class="badge">XAVFSIZ versiya</span></p>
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


class BlockedURL(ValueError):
    pass


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise BlockedURL("Redirect'larga ruxsat yo'q.")


def check_url(url: str) -> None:
    parts = urllib.parse.urlsplit(url)
    if parts.scheme not in ("http", "https") or not parts.hostname:  # TUZATILDI: sxema allow-list
        raise BlockedURL("Faqat http:// va https:// manzillariga ruxsat bor.")
    port = parts.port or (443 if parts.scheme == "https" else 80)
    try:
        infos = socket.getaddrinfo(parts.hostname, port, proto=socket.IPPROTO_TCP)
    except socket.gaierror:
        raise BlockedURL("Host topilmadi.")
    for info in infos:
        ip = ipaddress.ip_address(info[4][0].split("%")[0])
        if not ip.is_global:  # TUZATILDI: ichki/loopback/link-local manzillar taqiqlanadi
            raise BlockedURL("Ichki tarmoq manzillariga ruxsat yo'q.")


def fetch(url: str):
    check_url(url)
    opener = urllib.request.build_opener(NoRedirect)  # TUZATILDI: redirect yo'q
    with opener.open(url, timeout=5) as r:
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
        except BlockedURL as exc:
            error = str(exc)
        except Exception:
            error = "Yuklab bo'lmadi."
    return render_template_string(PAGE, url=url, body=body, title=title, status=status, error=error)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, threaded=True)
