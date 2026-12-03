# 03 — SQL Injection: login bypass

**Port:** http://127.0.0.1:8003 · **Ishga tushirish:** `./lab.sh start 03`

## Nazariya

**SQL Injection**: ilova foydalanuvchi kiritgan ma'lumotni SQL so'roviga oddiy matn sifatida
qo'shib qo'yadi. Natijada hujumchi so'rovning **mantiqini** o'zgartira oladi: autentifikatsiyani
aylanib o'tadi, boshqa jadvallarni o'qiydi, ba'zan ma'lumotlarni o'zgartiradi.

```python
# Zaif:
f"SELECT ... WHERE username = '{username}' AND password = '{password}'"
```

## Vazifa

UniPortal'da `admin` hisobi bor, lekin uning paroli tasodifiy va uni taxmin qilib bo'lmaydi.

1. Test hisob (`ali / ali123`) bilan kiring va sahifada ko'rsatilgan SQL so'rovini o'rganing.
2. Login maydoniga bitta qo'shtirnoq `'` yozing. Qanday xato chiqdi va nima uchun?
3. Parolni bilmasdan **admin** sifatida kiring va maxfiy kalitni (flag) oling.

## Qo'shimcha mashq

Xuddi shu ishni `sqlmap` bilan avtomatlashtirib ko'ring (faqat shu lab manziliga!):

```bash
sqlmap -u "http://127.0.0.1:8003/" --data "username=a&password=b" --batch
```

## Keyin

`./lab.sh secure 03`: parametrlangan so'rovli versiyada payload'lar oddiy matnga aylanadi.
