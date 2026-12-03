"""04 — OS Command Injection (ZAIF versiya).

"Tarmoq diagnostikasi" sahifasi foydalanuvchi kiritgan manzilni shell buyrug'iga qo'shib bajaradi.
"""
import hashlib
import hmac
import os
import subprocess

from flask import Flask, render_template_string, request

LAB_ID = "04-cmd-injection"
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
<html lang="uz"><head><meta charset="utf-8"><title>NetTools</title>
<style>
 body{font-family:system-ui,sans-serif;max-width:720px;margin:40px auto;padding:0 16px;background:#fafafa;color:#222}
 .badge{display:inline-block;padding:2px 8px;border-radius:99px;font-size:12px;background:#fde2e2;color:#9b1c1c}
 .box{background:#fff;border:1px solid #ddd;border-radius:8px;padding:16px;margin:14px 0}
 input{width:70%;padding:8px} button{padding:8px 14px}
 pre{background:#111;color:#cfc;padding:12px;border-radius:6px;white-space:pre-wrap;word-break:break-all;max-height:420px;overflow:auto}
</style></head><body>
<p><span class="badge">ZAIF versiya</span></p>
<h1>NetTools — server diagnostikasi</h1>
<div class="box">
  <form method="post">
    <input name="host" placeholder="IP yoki domen, masalan 127.0.0.1" value="{{ host }}">
    <button>Ping</button>
  </form>
</div>
{% if output is not none %}<div class="box"><b>Natija:</b><pre>{{ output }}</pre></div>{% endif %}
</body></html>"""


@app.route("/", methods=["GET", "POST"])
def index():
    host, output = "", None
    if request.method == "POST":
        host = request.form.get("host", "")[:300]
        # ZAIFLIK: foydalanuvchi kiritgan matn shell=True bilan buyruq satriga qo'shiladi
        cmd = f"ping -c 2 -W 1 {host}"
        try:
            res = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=10)
            output = (res.stdout + res.stderr)[-8000:] or "(bo'sh natija)"
        except subprocess.TimeoutExpired:
            output = "Vaqt tugadi (10 soniya)."
    return render_template_string(PAGE, host=host, output=output)


if __name__ == "__main__":
    write_flag()
    app.run(host="0.0.0.0", port=5000, threaded=True)
