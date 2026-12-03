"""05 — Path Traversal (XAVFSIZ versiya).

Tuzatishlar:
  1. Allow-list: faqat docs/ papkasida haqiqatan mavjud fayl nomlari qabul qilinadi.
  2. Qo'shimcha himoya: realpath bilan to'liq yo'l hisoblanadi va u docs/ ichida ekanligi tekshiriladi
     ("../", absolyut yo'l, symlink orqali chiqib ketishning oldi olinadi).
  3. Xato xabarida server yo'llari oshkor qilinmaydi.
"""
import hashlib
import hmac
import os

from flask import Flask, render_template_string, request

LAB_ID = "05-path-traversal"
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS_DIR = os.path.realpath(os.path.join(BASE, "docs"))
FLAG_FILE = os.environ.get("FLAG_FILE", "/flag/flag.txt")

app = Flask(__name__)


def make_flag(lab_id: str) -> str:
    if os.environ.get("FLAG"):  # lab.sh har bir labga faqat o'z flagini beradi (seed emas)
        return os.environ["FLAG"]
    seed = os.environ.get("FLAG_SEED", "change-me").encode()
    return "FLAG{" + hmac.new(seed, lab_id.encode(), hashlib.sha256).hexdigest()[:20] + "}"


def write_flag() -> None:
    os.makedirs(os.path.dirname(FLAG_FILE), exist_ok=True)
    with open(FLAG_FILE, "w", encoding="utf-8") as f:
        f.write(make_flag(LAB_ID) + "\n")


PAGE = """<!doctype html>
<html lang="uz"><head><meta charset="utf-8"><title>DocViewer</title>
<style>
 body{font-family:system-ui,sans-serif;max-width:760px;margin:40px auto;padding:0 16px;background:#fafafa;color:#222}
 .badge{display:inline-block;padding:2px 8px;border-radius:99px;font-size:12px;background:#def7ec;color:#03543f}
 .box{background:#fff;border:1px solid #ddd;border-radius:8px;padding:16px;margin:14px 0}
 pre{background:#f3f3f3;padding:12px;border-radius:6px;white-space:pre-wrap;word-break:break-all}
 .err{color:#b00}
</style></head><body>
<p><span class="badge">XAVFSIZ versiya</span></p>
<h1>DocViewer — kompaniya hujjatlari</h1>
<div class="box">
  <b>Hujjatlar:</b>
  <ul>{% for d in docs %}<li><a href="/view?file={{ d }}">{{ d }}</a></li>{% endfor %}</ul>
</div>
{% if name %}
<div class="box">
  <b>{{ name }}</b>
  {% if error %}<p class="err">{{ error }}</p>{% else %}<pre>{{ content }}</pre>{% endif %}
</div>
{% endif %}
</body></html>"""


def list_docs():
    return sorted(f for f in os.listdir(DOCS_DIR) if os.path.isfile(os.path.join(DOCS_DIR, f)))


@app.route("/")
def index():
    return render_template_string(PAGE, docs=list_docs(), name=None)


@app.route("/view")
def view():
    name = request.args.get("file", "")
    content, error = "", None
    # TUZATILDI: 1) allow-list  2) realpath + papka ichidaligini tekshirish
    path = os.path.realpath(os.path.join(DOCS_DIR, name))
    if name not in list_docs() or os.path.commonpath([DOCS_DIR, path]) != DOCS_DIR:
        error = "Bunday hujjat yo'q."
    else:
        with open(path, encoding="utf-8", errors="replace") as f:
            content = f.read(20000)
    return render_template_string(PAGE, docs=list_docs(), name=name, content=content, error=error)


if __name__ == "__main__":
    write_flag()
    app.run(host="0.0.0.0", port=5000, threaded=True)
