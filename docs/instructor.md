# O'qituvchi uchun qo'llanma

## Flaglar qanday ishlaydi

Har bir flag quyidagicha hisoblanadi:

```
FLAG{ HMAC-SHA256(FLAG_SEED, lab_id)[:20] }
```

`FLAG_SEED` talabaning `.env` faylida saqlanadi (`./lab.sh init` yaratadi). Seed har xil bo'lgani
uchun flaglar ham har xil: talabalar bir-biridan flag ko'chira olmaydi.

`lab.sh` har bir flagni oldindan hisoblab, `.env` ga `FLAG_03` ... `FLAG_08` ko'rinishida yozadi.
Lab konteynerlari seed'ni **olmaydi**, faqat o'z flagini oladi. Shuning uchun command injection yoki
SSRF orqali konteyner muhitini (`env`) o'qigan talaba boshqa labs flaglarini hisoblay olmaydi.
Seed faqat portal (tekshirish uchun) va admin bot konteynerlarida bo'ladi.

## Seed'larni tarqatish (tavsiya etiladi)

Flaglarni o'zingiz tekshira olishingiz uchun seed'larni siz bering:

1. Har bir talabaga tasodifiy seed yarating va jadvalda saqlang:
   ```bash
   for s in ali_valiyev dilnoza_k sardor_m; do echo "$s,$(openssl rand -hex 8)"; done > seeds.csv
   ```
2. Talaba o'z seed'i bilan ishga tushiradi:
   ```bash
   ./lab.sh init --name ali_valiyev --seed 3f9a1c0b7e2d4a58
   ```
3. Talaba topshirgan flagni tekshirish:
   ```bash
   python3 -c "import hmac,hashlib,sys; print('FLAG{'+hmac.new(sys.argv[1].encode(), sys.argv[2].encode(), hashlib.sha256).hexdigest()[:20]+'}')" 3f9a1c0b7e2d4a58 03-sqli-login
   ```

## Yechimlar

Yechimlar bu repo'da **yo'q** (talabalar ko'rmasligi uchun). Ular alohida `websec-lab-instructor`
papkasida yoki private repo'da saqlanadi.

## Dars rejasi bo'yicha tavsiya

| Dars | Labs | Mavzu |
|------|------|-------|
| 1 | 03, 05 | Kirish ma'lumotlariga ishonmaslik; SQL va fayl yo'llari |
| 2 | 04 | Shell va OS buyruqlari, eng kam huquq tamoyili |
| 3 | 01, 02 | XSS, Same-Origin Policy, cookie, CSP |
| 4 | 06, 07 | Access control va sessiyalar: IDOR, CSRF, SameSite |
| 5 | 08 | SSRF, ichki tarmoq, bulut metadata |
| 6 | hammasi `secure` | Kod tahlili: tuzatishlarni `diff` bilan o'rganish |

## Kelgusi labs (reja)

SSTI, XXE, JWT, File Upload, scoreboard.
Qo'shish tartibi: [adding-a-lab.md](adding-a-lab.md).
