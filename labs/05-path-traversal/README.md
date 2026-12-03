# 05 — Path Traversal

**Port:** http://127.0.0.1:8005 · **Ishga tushirish:** `./lab.sh start 05`

## Nazariya

**Path Traversal** (Directory Traversal): ilova fayl nomini foydalanuvchidan oladi va uni
tekshirmasdan fayl tizimidan o'qiydi. `../` ("bitta papka yuqoriga") ketma-ketligi yordamida
hujumchi ruxsat berilgan papkadan chiqib, serverdagi istalgan faylni o'qiy oladi: konfiguratsiya,
kalitlar, `/etc/passwd` va hokazo.

## Vazifa

DocViewer kompaniya hujjatlarini `/view?file=...` orqali ko'rsatadi.

1. Biror hujjatni oching va URL'ga qarang.
2. Hujjatlar papkasidan tashqaridagi faylni o'qing (masalan, `/etc/passwd`).
3. Serverdagi maxfiy `flag.txt` faylini toping va o'qing.

## Vositalar

Brauzer manzil satri, Burp Repeater yoki `curl`:

```bash
curl "http://127.0.0.1:8005/view?file=welcome.txt"
```

## Keyin

`./lab.sh secure 05`: allow-list va `realpath` tekshiruvi qo'shilgan versiya.
