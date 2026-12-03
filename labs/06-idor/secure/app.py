"""06 — IDOR: Insecure Direct Object Reference (XAVFSIZ versiya).

Tuzatishlar:
  1. Har bir so'rovda obyekt egasi serverda tekshiriladi (authorization), sahifada ham, API'da ham.
  2. Begona obyekt uchun 404 qaytariladi: 403 uning mavjudligini oshkor qilgan bo'lardi.
  Qo'shimcha: ketma-ket ID o'rniga UUID ishlatish taxminni qiyinlashtiradi, lekin tekshiruvning O'RNINI BOSMAYDI.
"""
import hashlib
import hmac
import os

from flask import Flask, abort, jsonify, redirect, render_template_string, request, session

LAB_ID = "06-idor"
SEED = os.environ.get("FLAG_SEED", "change-me")

app = Flask(__name__)
app.secret_key = os.urandom(32)  # har ishga tushganda yangi; taxmin qilib bo'lmaydi


def make_flag(lab_id: str) -> str:
    if os.environ.get("FLAG"):  # lab.sh har bir labga faqat o'z flagini beradi (seed emas)
        return os.environ["FLAG"]
    return "FLAG{" + hmac.new(SEED.encode(), lab_id.encode(), hashlib.sha256).hexdigest()[:20] + "}"


USERS = {
    "admin": {"password": os.urandom(16).hex(), "name": "Administrator"},
    "ali": {"password": "ali123", "name": "Ali Valiyev"},
    "vali": {"password": "qwerty", "name": "Vali Aliyev"},
}
NOTES = {
    1: {"owner": "admin", "title": "Server kalitlari", "body": "Maxfiy: " + make_flag(LAB_ID)},
    2: {"owner": "ali", "title": "Xaridlar", "body": "Non, sut, choy."},
    3: {"owner": "ali", "title": "Dars jadvali", "body": "Dushanba: Tarmoq xavfsizligi, 2-juft."},
    4: {"owner": "vali", "title": "Shaxsiy", "body": "Onamning tug'ilgan kuni 12-mart."},
}

PAGE = """<!doctype html>
<html lang="uz"><head><meta charset="utf-8"><title>NoteBox</title>
<style>
 body{font-family:system-ui,sans-serif;max-width:720px;margin:40px auto;padding:0 16px;background:#fafafa;color:#222}
 .badge{display:inline-block;padding:2px 8px;border-radius:99px;font-size:12px;background:#def7ec;color:#03543f}
 .box{background:#fff;border:1px solid #ddd;border-radius:8px;padding:16px;margin:14px 0}
 input{padding:8px;margin:0 6px 8px 0} button{padding:8px 14px} .err{color:#b00}
</style></head><body>
<p><span class="badge">XAVFSIZ versiya</span> {% if user %}· {{ user }} · <a href="/logout">chiqish</a>{% endif %}</p>
<h1>NoteBox</h1>
{{ body | safe }}
</body></html>"""


def page(body_tpl, **ctx):
    body = render_template_string(body_tpl, **ctx)
    return render_template_string(PAGE, body=body, user=session.get("user"))


@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        u, p = request.form.get("username", ""), request.form.get("password", "")
        if u in USERS and USERS[u]["password"] == p:
            session["user"] = u
            return redirect("/")
        return page('<div class="box err">Login yoki parol noto\'g\'ri.</div><a href="/">Orqaga</a>')
    if "user" not in session:
        return page("""<div class="box"><form method="post">
          <input name="username" placeholder="Login"><input name="password" type="password" placeholder="Parol">
          <button>Kirish</button></form><small>Test hisob: ali / ali123</small></div>""")
    mine = {i: n for i, n in NOTES.items() if n["owner"] == session["user"]}
    return page("""<div class="box"><b>Mening eslatmalarim</b><ul>
      {% for i, n in notes.items() %}<li><a href="/note/{{ i }}">{{ n.title }}</a>
      <small>(<a href="/api/notes/{{ i }}">JSON</a>)</small></li>{% endfor %}</ul></div>""", notes=mine)


def owned_note(note_id):
    # TUZATILDI: obyekt joriy foydalanuvchiga tegishli bo'lmasa, xuddi mavjud emasdek javob beramiz
    n = NOTES.get(note_id)
    if n is None or n["owner"] != session.get("user"):
        abort(404)
    return n


@app.route("/note/<int:note_id>")
def note(note_id):
    if "user" not in session:
        return redirect("/")
    n = owned_note(note_id)
    return page('<div class="box"><h3>{{ n.title }}</h3><p>{{ n.body }}</p></div><a href="/">← Orqaga</a>', n=n)


@app.route("/api/notes/<int:note_id>")
def api_note(note_id):
    if "user" not in session:
        return jsonify(error="login kerak"), 401
    n = owned_note(note_id)
    return jsonify(id=note_id, **n)


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, threaded=True)
