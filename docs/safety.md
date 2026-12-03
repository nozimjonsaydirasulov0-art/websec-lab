# Xavfsizlik qoidalari

Laboratoriyadan foydalanishdan oldin o'qing.

1. **Faqat shu labda.** Bu yerda o'rgangan usullarni faqat `127.0.0.1` dagi lab ilovalarida qo'llang.
   Universitet tarmog'i, saytlar yoki boshqa odamlarning tizimlarini egasining **yozma ruxsatisiz**
   skanerlash va ularga hujum qilish O'zbekiston Respublikasi Jinoyat kodeksiga ko'ra jinoyat hisoblanadi.
2. **Internetga chiqarmang.** `docker-compose.yml` dagi `127.0.0.1:` bog'lanishini `0.0.0.0` ga
   o'zgartirmang va labni serverga yoki bulutga joylamang.
3. **Real ma'lumot ishlatmang.** Lablarga haqiqiy parol, telefon raqam yoki shaxsiy ma'lumot kiritmang.
4. **Konteyner ichida qoling.** Command injection labida konteynerdan tashqariga chiqishga
   (Docker socket, host fayllari) urinmang: bu kursning maqsadi emas.
5. **Ish tugagach o'chiring:** `./lab.sh down`.

Mas'uliyatli oshkor qilish (responsible disclosure): real tizimda zaiflik topsangiz, uni ekspluatatsiya
qilmang. Tizim egasiga yoki o'qituvchingizga xabar bering.
