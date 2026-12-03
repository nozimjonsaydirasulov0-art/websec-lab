# Maslahatlar

## 1-maslahat: filtrni o'rganing
`<script>alert(1)</script>` yozing va sahifa manbasiga qarang (Ctrl+U). Nima o'chdi? Endi `<SCRIPT>` deb sinab ko'ring.

## 2-maslahat: boshqa yo'llar
Filtr faqat bitta tegni biladi. Skript faqat `<script>` ichida ishlamaydi: `<img>`, `<svg>` kabi teglarning
`onerror`, `onload` atributlari ham JavaScript bajaradi.

## 3-maslahat: ma'lumotni olib chiqish
Admin uchun payload: cookie'ni `http://portal:5000/c?d=` manziliga yuboring.
Sizning brauzeringiz `portal` nomini tanimaydi, bu normal holat: bu nom faqat ichki tarmoqdagi admin bot uchun.
O'zingiz sinab ko'rish uchun `http://127.0.0.1:8000/c?d=` manzilidan foydalaning.
