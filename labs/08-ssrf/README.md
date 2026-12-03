# 08 — SSRF (Server-Side Request Forgery)

**Port:** http://127.0.0.1:8008 · **Ishga tushirish:** `./lab.sh start 08`

## Nazariya

**SSRF**: ilova foydalanuvchi bergan URL bo'yicha **server nomidan** so'rov yuboradi. Server odatda
ichki tarmoqqa (ma'lumotlar bazasi, admin panellar, bulut metadata xizmati `169.254.169.254`)
kira oladi, tashqi foydalanuvchi esa kira olmaydi. SSRF orqali hujumchi serverni "proksi" sifatida
ishlatib, ichki xizmatlarga murojaat qiladi.

Real misol: 2019-yilda Capital One'dan 100 milliondan ortiq mijoz ma'lumotlari SSRF va bulut
metadata xizmati orqali o'g'irlangan.

## Vazifa

LinkPeek istalgan URL'ning mazmunini ko'rsatadi.

1. Oddiy ishlashini tekshiring: `http://portal:5000/` yoki internet bor bo'lsa `https://example.com`.
2. Sahifa manbasini o'rganing (Ctrl+U). Ichki infratuzilma haqida biror ma'lumot bormi?
3. Kali'dan to'g'ridan-to'g'ri ochib bo'lmaydigan ichki xizmatga LinkPeek orqali murojaat qiling.
4. Ichki API'dan flag'ni toping.

**Qo'shimcha:** `file://` sxemasi bilan serverdagi fayllarni o'qib bo'ladimi? (`/etc/hostname`)

## Arxitektura

```
Kali ──> 127.0.0.1:8008 (ssrf) ──> internal-api:5000   ← faqat "internal" tarmoqda, porti tashqariga ochilmagan
```

## Keyin

`./lab.sh secure 08`: sxema allow-list, IP tekshiruvi va redirect'larni taqiqlash.
