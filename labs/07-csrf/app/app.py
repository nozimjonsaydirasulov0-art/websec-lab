"""07 — CSRF: Cross-Site Request Forgery (ZAIF versiya).

Admin boshqa foydalanuvchini admin qilishi mumkin. So'rovda CSRF token yo'q, endpoint GET'ni ham
qabul qiladi, sessiya cookie'sida SameSite atributi o'rnatilmagan.
"""
import hashlib
import hmac
import os

from flask import Flask, abort, redirect, render_template_string, request, session

LAB_ID = "07-csrf"
SEED = os.environ.get("FLAG_SEED", "change-me")

app = Flask(__name__)
app.secret_key = os.urandom(32)  # har ishga tushganda yangi; taxmin qilib bo'lmaydi


def make_flag(lab_id: str) -> str:
    if os.environ.get("FLAG"):  # lab.sh har bir labga faqat o'z flagini beradi (seed emas)
        return os.environ["FLAG"]
    return "FLAG{" + hmac.new(SEED.encode(), lab_id.encode(), hashlib.sha256).hexdigest()[:20] + "}"


def bot_token() -> str:
    # Admin bot shu token bilan admin sifatida kiradi (talabalar uchun emas)
    return hmac.new(make_flag(LAB_ID).encode(), b"bot-login", hashlib.sha256).hexdigest()[:32]


USERS = {
    "admin": {"password": os.urandom(16).hex(), "role": "admin"},
    "ali": {"password": "ali123", "role": "user"},
    "vali": {"password": "qwerty", "role": "user"},
}

PAGE = """<!doctype html>
<html lang="uz"><head><meta charset="utf-8"><title>UniAdmin</title>
<style>
 body{font-family:system-ui,sans-serif;max-width:720px;margin:40px auto;padding:0 16px;background:#fafafa;color:#222}
 .badge{display:inline-block;padding:2px 8px;border-radius:99px;font-size:12px;background:#fde2e2;color:#9b1c1c}
 .box{background:#fff;border:1px solid #ddd;border-radius:8px;padding:16px;margin:14px 0}
 input{padding:8px;margin:0 6px 8px 0} button{padding:6px 12px} code{background:#eee;padding:1px 4px}
 table{border-collapse:collapse;width:100%} td,th{border-bottom:1px solid #eee;padding:6px;text-align:left}
</style></head><body>
<p><span class="badge">ZAIF versiya</span> · <a href="/">Bosh sahifa</a> · <a href="/docs">API hujjatlari</a>
{% if user %}· {{ user }} · <a href="/logout">chiqish</a>{% endif %}</p>
<h1>UniAdmin</h1>
{{ body | safe }}
</body></html>"""


def page(body_tpl, **ctx):
    return render_template_string(PAGE, body=render_template_string(body_tpl, **ctx), user=session.get("user"))


LOGIN = """<div class="box"><form method="post" action="/login">
<input name="username" placeholder="Login"><input name="password" type="password" placeholder="Parol">
<button>Kirish</button></form><small>Test hisob: ali / ali123</small>
{% if err %}<p style="color:#b00">Login yoki parol noto'g'ri.</p>{% endif %}</div>"""

DASH = """
<div class="box">
  <p>Siz: <b>{{ user }}</b>, rol: <b>{{ role }}</b></p>
  {% if role == "admin" and user != "admin" %}
    <p>🎉 Tabriklaymiz, siz admin bo'ldingiz! Flag: <code>{{ flag }}</code></p>
  {% elif role != "admin" %}
    <p>Flag faqat adminlarga ko'rinadi. Admin sizni admin qilishi kerak... yoki uni bunga "majburlash" kerak.</p>
  {% endif %}
</div>
{% if role == "admin" %}
<div class="box"><b>Admin paneli: foydalanuvchilar</b>
<table><tr><th>Login</th><th>Rol</th><th></th></tr>
{% for name, u in users.items() %}
<tr><td>{{ name }}</td><td>{{ u.role }}</td><td>
{% if u.role != "admin" %}
<form method="post" action="/admin/promote" style="margin:0"><input type="hidden" name="user" value="{{ name }}"><button>Admin qilish</button></form>
{% endif %}</td></tr>
{% endfor %}</table></div>
{% endif %}"""

DOCS = """<div class="box"><h3>API hujjatlari (ichki)</h3>
<table>
<tr><th>Metod</th><th>Manzil</th><th>Parametrlar</th><th>Kim uchun</th></tr>
<tr><td>POST</td><td><code>/login</code></td><td>username, password</td><td>hamma</td></tr>
<tr><td>POST</td><td><code>/admin/promote</code></td><td>user</td><td>faqat admin</td></tr>
<tr><td>GET</td><td><code>/logout</code></td><td>—</td><td>hamma</td></tr>
</table></div>"""


@app.route("/")
def index():
    if "user" not in session:
        return page(LOGIN, err=False)
    user = session["user"]
    return page(DASH, user=user, role=USERS[user]["role"], users=USERS, flag=make_flag(LAB_ID))


@app.route("/login", methods=["POST"])
def login():
    u, p = request.form.get("username", ""), request.form.get("password", "")
    if u in USERS and hmac.compare_digest(USERS[u]["password"], p):
        session["user"] = u
        return redirect("/")
    return page(LOGIN, err=True)


@app.route("/bot-login")
def bot_login():
    if not hmac.compare_digest(request.args.get("token", ""), bot_token()):
        abort(403)
    session["user"] = "admin"
    return "ok"


# ZAIFLIK: 1) CSRF token yo'q  2) GET ham qabul qilinadi  3) request.values = GET + POST parametrlari
@app.route("/admin/promote", methods=["GET", "POST"])
def promote():
    user = session.get("user")
    if not user or USERS[user]["role"] != "admin":
        abort(403)
    target = request.values.get("user", "")
    if target in USERS:
        USERS[target]["role"] = "admin"
    return redirect("/")


@app.route("/docs")
def docs():
    return page(DOCS)


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, threaded=True)
