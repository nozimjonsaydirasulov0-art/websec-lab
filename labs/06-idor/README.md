# 06 — IDOR (Insecure Direct Object Reference)

**Port:** http://127.0.0.1:8006 · **Ishga tushirish:** `./lab.sh start 06`

## Nazariya

**IDOR** — *Broken Access Control* turidagi zaiflik. Ilova obyektga (hujjat, buyurtma, profil)
uning identifikatori orqali murojaat qiladi (`/note/3`), lekin so'rov yuborgan foydalanuvchiga bu
obyektni ko'rish **ruxsati borligini tekshirmaydi**. Natijada ID'ni o'zgartirib, boshqa odamlarning
ma'lumotlarini ko'rish mumkin.

OWASP Top 10 ro'yxatida *Broken Access Control* 1-o'rinda turadi.

## Vazifa

1. `ali / ali123` bilan kiring va o'z eslatmalaringizni oching. URL'ga e'tibor bering.
2. Boshqa foydalanuvchilarning eslatmalarini o'qing.
3. Admin eslatmasidan flag'ni toping.

## Qo'shimcha mashq

Burp Intruder bilan (yoki bash tsiklida) 1 dan 20 gacha bo'lgan barcha ID'larni tekshiring:

```bash
for i in $(seq 1 20); do curl -s -b "session=<cookie>" http://127.0.0.1:8006/api/notes/$i; echo; done
```

## Keyin

`./lab.sh secure 06`: egalik tekshiruvi qo'shilgan. Begona ID endi 404 qaytaradi.
