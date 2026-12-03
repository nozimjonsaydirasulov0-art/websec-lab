# 07 — CSRF (Cross-Site Request Forgery)

**Port:** http://127.0.0.1:8007 · **Ishga tushirish:** `./lab.sh start 07`

## Nazariya

Brauzer saytga so'rov yuborganda o'sha saytning cookie'larini (jumladan sessiya cookie'sini)
avtomatik qo'shib yuboradi, **so'rovni qaysi sayt boshlaganidan qat'i nazar**. CSRF hujumida
hujumchi o'z saytiga yashirin forma yoki havola joylaydi. Tizimga kirgan qurbon bu saytni ochganda,
uning brauzeri zaif saytga qurbon nomidan so'rov yuboradi: parolni almashtiradi, pul o'tkazadi
yoki rolni o'zgartiradi.

Himoya usullari: CSRF token, `SameSite` cookie, `Origin`/`Referer` tekshiruvi. Bundan tashqari,
holatni o'zgartiruvchi amallar **hech qachon GET orqali bajarilmasligi** kerak.

## Vazifa

UniAdmin'da admin foydalanuvchini admin qilishi mumkin. Siz `ali / ali123` hisobiga egasiz.

1. Tizimga kiring va **API hujjatlari** sahifasini o'rganing.
2. Portalning **Exploit server** sahifasida (http://127.0.0.1:8000/exploit/edit) hujum sahifasini yozing.
   Admin uni ochganda `ali` admin bo'lib qolishi kerak.
3. "Saqlash va adminga yuborish" tugmasini bosing.
4. `ali` sifatida sahifani yangilang va flag'ni oling.

> Admin bot ichki tarmoqda: payload'da lab manzili `http://csrf:5000`.

## SameSite haqida eslatma

Zamonaviy Chrome `SameSite` atributisiz cookie'larni `Lax` deb hisoblaydi, ya'ni boshqa saytdan
kelgan POST so'rovlarga ularni qo'shmaydi (yangi o'rnatilgan cookie uchun 2 daqiqalik istisno bor).
POST hujumi ishlamasa, nima uchunligini o'ylab ko'ring va boshqa yo'l qidiring.

## Keyin

`./lab.sh secure 07`: CSRF token, faqat POST va `SameSite=Strict`.
