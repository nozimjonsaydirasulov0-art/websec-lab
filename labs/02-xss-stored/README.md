# 02 — Stored XSS (filtrni aylanib o'tish)

**Port:** http://127.0.0.1:8002 · **Ishga tushirish:** `./lab.sh start 02`

## Nazariya

*Stored* (saqlanadigan) XSS'da payload serverda saqlanadi (izoh, profil, xabar) va sahifani ochgan
**har bir** foydalanuvchida ishga tushadi. Bu reflected XSS'dan xavfliroq, chunki qurbonni maxsus
havolaga bosishga undash shart emas.

Ko'p dasturchilar xavfli so'zlarni o'chiradigan "qora ro'yxat" filtr yozadi. Bunday filtrlarni deyarli
har doim aylanib o'tish mumkin: HTML'da skript ishga tushirishning yuzlab usuli bor.

## Vazifa

Mehmonlar kitobi izohlarni saqlaydi. Dasturchi `<script>` tegini o'chiradigan filtr qo'shgan.

1. Filtr qanday ishlashini aniqlang: nimani o'chiradi, nimani o'chirmaydi?
2. Filtrni aylanib o'tadigan izoh qoldiring.
3. "Adminni chaqirish" tugmasini bosing. Admin kitobni ochganda uning `flag` cookie'si collector'ga kelsin.
4. Flag'ni http://127.0.0.1:8000/collector sahifasidan oling va topshiring.

## Keyin

`./lab.sh secure 02` bilan xavfsiz versiyani yoqing va farqini o'rganing. Asosiy saboq:
**kirishni "tozalash" emas, chiqishda kontekstga mos kodlash.**
