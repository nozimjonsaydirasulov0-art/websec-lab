"""03 — SQL Injection: login bypass (ZAIF versiya).

Login so'rovi foydalanuvchi kiritgan ma'lumotni SQL matniga to'g'ridan-to'g'ri qo'shib quradi.
"""
import hashlib
import hmac
import os
import secrets
import sqlite3

from flask import Flask, render_template_string, request

LAB_ID = "03-sqli-login"
DB_PATH = "/tmp/sqli-login.db"
SHOW_QUERY = True  # o'quv maqsadida bajarilgan SQL so'rovi sahifada ko'rsatiladi

app = Flask(__name__)


def make_flag(lab_id: str) -> str:
    if os.environ.get("FLAG"):  # lab.sh har bir labga faqat o'z flagini beradi (seed emas)
        return os.environ["FLAG"]
    seed = os.environ.get("FLAG_SEED", "change-me").encode()
    return "FLAG{" + hmac.new(seed, lab_id.encode(), hashlib.sha256).hexdigest()[:20] + "}"


def init_db() -> None:
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
    conn = sqlite3.connect(DB_PATH)
    conn.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, username TEXT, password TEXT, role TEXT)")
    conn.executemany(
        "INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
        [
            ("admin", secrets.token_hex(16), "admin"),  # parol tasodifiy — taxmin qilib bo'lmaydi
            ("ali", "ali123", "user"),
            ("vali", "qwerty", "user"),
        ],
    )
    conn.commit()
    conn.close()


PAGE = """<!doctype html>
<html lang="uz"><head><meta charset="utf-8"><title>UniPortal — kirish</title>
<style>
 body{font-family:system-ui,sans-serif;max-width:560px;margin:40px auto;padding:0 16px;background:#fafafa;color:#222}
 .badge{display:inline-block;padding:2px 8px;border-radius:99px;font-size:12px;background:#fde2e2;color:#9b1c1c}
 .box{background:#fff;border:1px solid #ddd;border-radius:8px;padding:16px;margin:14px 0}
 input{width:100%;padding:8px;box-sizing:border-box;margin-bottom:8px} button{padding:8px 14px}
 pre{background:#111;color:#9fe;padding:10px;border-radius:6px;white-space:pre-wrap;word-break:break-all}
 .err{color:#b00}
</style></head><body>
<p><span class="badge">ZAIF versiya</span></p>
<h1>UniPortal</h1>
<div class="box">
  <form method="post">
    <input name="username" placeholder="Login" autocomplete="off">
    <input name="password" placeholder="Parol" type="password">
    <button>Kirish</button>
  </form>
  <p style="font-size:13px;color:#666">Test hisob: ali / ali123</p>
</div>
{% if query %}<div class="box"><b>Bajarilgan SQL:</b><pre>{{ query }}</pre></div>{% endif %}
{% if error %}<div class="box err"><b>SQL xatosi:</b> {{ error }}</div>{% endif %}
{% if user %}
<div class="box">
  <h3>Xush kelibsiz, {{ user.username }}! (rol: {{ user.role }})</h3>
  {% if user.role == "admin" %}<p>Admin paneli. Maxfiy kalit: <code>{{ flag }}</code></p>
  {% else %}<p>Flag faqat <b>admin</b> uchun ko'rinadi.</p>{% endif %}
</div>
{% elif failed %}<div class="box err">Login yoki parol noto'g'ri.</div>{% endif %}
</body></html>"""


@app.route("/", methods=["GET", "POST"])
def login():
    ctx = {"query": None, "error": None, "user": None, "failed": False, "flag": None}
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")
        # ZAIFLIK: satrlarni birlashtirib SQL qurish (string concatenation)
        query = f"SELECT id, username, role FROM users WHERE username = '{username}' AND password = '{password}'"
        if SHOW_QUERY:
            ctx["query"] = query
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        try:
            row = conn.execute(query).fetchone()
        except sqlite3.Error as exc:
            row = None
            ctx["error"] = str(exc)
        finally:
            conn.close()
        if row:
            ctx["user"] = dict(row)
            if row["role"] == "admin":
                ctx["flag"] = make_flag(LAB_ID)
        elif not ctx["error"]:
            ctx["failed"] = True
    return render_template_string(PAGE, **ctx)


if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000, threaded=True)
