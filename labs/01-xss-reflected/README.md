# 01 — Reflected XSS

**Port:** http://127.0.0.1:8001 · **Ishga tushirish:** `./lab.sh start 01`

## Nazariya

**Cross-Site Scripting (XSS)** — hujumchi o'z JavaScript kodini boshqa foydalanuvchi brauzerida,
zaif sayt nomidan ishga tushirishi. *Reflected* (aks ettirilgan) XSS'da payload so'rovning o'zida
(masalan, URL parametrida) keladi va server uni javob sahifasiga tozalamasdan qaytaradi.

Nega xavfli: skript sayt domenida ishlagani uchun `document.cookie`, sahifadagi ma'lumotlar va
foydalanuvchi nomidan so'rov yuborish imkoniyatiga ega bo'ladi.

## Vazifa

CyberShop do'konida qidiruv funksiyasi bor. Admin "Adminga xabar berish" sahifasidagi havolalarni
o'z brauzerida ochadi va uning brauzerida `flag` nomli cookie bor.

1. Qidiruv maydonida JavaScript ishlashini isbotlang (`alert`).
2. Admin cookie'sini o'g'irlaydigan havola tuzing va uni adminga yuboring.
3. Cookie'ni **Collector** sahifasida (http://127.0.0.1:8000/collector) ko'ring va flag'ni topshiring.

> Admin bot ichki tarmoqda ishlaydi, shuning uchun u collector'ga `http://portal:5000/c` orqali murojaat qiladi.

## Vositalar

Brauzer, Burp Suite (Repeater), DevTools (F12).

## Keyin

`./lab.sh secure 01` — xavfsiz versiyani ishga tushiring, payload'ingiz endi ishlamasligini ko'ring
va `app/app.py` bilan `secure/app.py` farqini o'rganing:

```bash
diff labs/01-xss-reflected/app/app.py labs/01-xss-reflected/secure/app.py
```
