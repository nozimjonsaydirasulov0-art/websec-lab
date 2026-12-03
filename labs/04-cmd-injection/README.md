# 04 — OS Command Injection

**Port:** http://127.0.0.1:8004 · **Ishga tushirish:** `./lab.sh start 04`

## Nazariya

**Command Injection**: ilova foydalanuvchi kiritgan matnni operatsion tizim buyrug'iga qo'shib
shell orqali bajaradi. Shell `;`, `&&`, `|`, `$( )` kabi belgilarni maxsus talqin qilgani uchun
hujumchi o'z buyrug'ini qo'sha oladi va serverda ilova huquqlari bilan istalgan buyruqni bajaradi.

Bu eng xavfli zaifliklardan biri: ko'pincha serverni to'liq egallashga olib keladi.

## Vazifa

NetTools sahifasi kiritilgan manzilga `ping` yuboradi.

1. Oddiy ishlashini tekshiring: `127.0.0.1`.
2. Qo'shimcha buyruq bajarib bo'lishini isbotlang (`id`, `whoami`).
3. Server fayl tizimidan `flag.txt` faylini toping va o'qing.

> Lab konteyner ichida, oddiy (root bo'lmagan) foydalanuvchi bilan ishlaydi. Shuning uchun bu yerda
> sinab ko'rish sizning Kali tizimingizga zarar yetkazmaydi. Konteynerni buzib qo'ysangiz: `./lab.sh reset 04`.

## Keyin

`./lab.sh secure 04`: allow-list tekshiruvi va `shell=True` siz chaqiruv. Payload'laringiz
"Noto'g'ri manzil" xabarini qaytaradi.
