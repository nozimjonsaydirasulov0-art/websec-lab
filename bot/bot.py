"""Admin bot: XSS va CSRF labs uchun "qurbon" brauzer.

So'rov: POST /visit
  {"lab": "...", "path": "/..."}               -> labning o'z sahifasini ochadi
  {"lab": "...", "url": "http://portal:5000/exploit"} -> portal exploit serverini ochadi (CSRF)
Bot avval labga "admin" sifatida kiradi:
  auth=cookie -> flag'ni `flag` cookie'siga yozadi (XSS labs)
  auth=login  -> /bot-login?token=... orqali admin sessiyasini oladi (CSRF lab)
Faqat ichki lab manzillari va portal exploit serveriga kiradi.
"""
import hashlib
import hmac
import logging
import os
import threading
import time
import urllib.parse

from flask import Flask, jsonify, request
from selenium import webdriver
from selenium.webdriver.chrome.service import Service

FLAG_SEED = os.environ.get("FLAG_SEED", "change-me")
VISIT_SECONDS = float(os.environ.get("VISIT_SECONDS", "4"))
EXPLOIT_HOST = "portal:5000"

# lab id -> ichki manzil (docker-compose servis nomi) va kirish usuli
LABS = {
    "01-xss-reflected": {"origin": "http://xss-reflected:5000", "auth": "cookie"},
    "02-xss-stored": {"origin": "http://xss-stored:5000", "auth": "cookie"},
    "07-csrf": {"origin": "http://csrf:5000", "auth": "login"},
}

logging.basicConfig(level=logging.INFO, format="%(asctime)s bot: %(message)s")
log = logging.getLogger("bot")
app = Flask(__name__)
slots = threading.Semaphore(2)  # bir vaqtda ko'pi bilan 2 ta brauzer


def make_flag(lab_id: str) -> str:
    digest = hmac.new(FLAG_SEED.encode(), lab_id.encode(), hashlib.sha256).hexdigest()
    return "FLAG{" + digest[:20] + "}"


def make_driver():
    opts = webdriver.ChromeOptions()
    opts.binary_location = "/usr/bin/chromium"
    for arg in ("--headless=new", "--no-sandbox", "--disable-dev-shm-usage", "--disable-gpu",
                "--disable-extensions", "--no-first-run"):
        opts.add_argument(arg)
    opts.set_capability("unhandledPromptBehavior", "accept")  # alert() botni to'xtatib qo'ymasin
    driver = webdriver.Chrome(service=Service("/usr/bin/chromedriver"), options=opts)
    driver.set_page_load_timeout(10)
    return driver


def bot_token() -> str:
    return hmac.new(make_flag("07-csrf").encode(), b"bot-login", hashlib.sha256).hexdigest()[:32]


def run_visit(lab: str, target: str) -> None:
    if not slots.acquire(timeout=30):
        log.warning("band: %s %s tashlab yuborildi", lab, target)
        return
    driver = None
    try:
        cfg = LABS[lab]
        origin = cfg["origin"]
        driver = make_driver()
        if cfg["auth"] == "cookie":
            driver.get(origin + "/")
            driver.add_cookie({"name": "flag", "value": make_flag(lab), "path": "/"})
        else:
            driver.get(origin + "/bot-login?token=" + bot_token())
        log.info("tashrif: %s", target)
        driver.get(target)
        time.sleep(VISIT_SECONDS)
    except Exception as exc:  # payload sahifani buzsa ham bot ishlashda davom etsin
        log.info("tashrif xatosi (%s): %s", lab, str(exc).splitlines()[0] if str(exc) else exc)
    finally:
        if driver is not None:
            try:
                driver.quit()
            except Exception:
                pass
        slots.release()


@app.post("/visit")
def visit():
    data = request.get_json(silent=True) or {}
    lab = data.get("lab")
    if lab not in LABS:
        return jsonify(ok=False, error="noma'lum lab"), 400
    if "url" in data:
        url = data["url"]
        parts = urllib.parse.urlsplit(url) if isinstance(url, str) else None
        if not parts or parts.scheme != "http" or parts.netloc != EXPLOIT_HOST or not parts.path.startswith("/exploit"):
            return jsonify(ok=False, error="faqat http://portal:5000/exploit manziliga ruxsat bor"), 400
        target = url
    else:
        path = data.get("path", "/")
        if not isinstance(path, str) or not path.startswith("/") or path.startswith("//") or len(path) > 4000:
            return jsonify(ok=False, error="yo'l '/' bilan boshlanishi kerak"), 400
        target = LABS[lab]["origin"] + path
    threading.Thread(target=run_visit, args=(lab, target), daemon=True).start()
    return jsonify(ok=True)


@app.get("/health")
def health():
    return jsonify(ok=True)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, threaded=True)
