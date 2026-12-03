# Maslahatlar

## 1-maslahat: qaysi so'rov kerak?
API hujjatlariga ko'ra admin `/admin/promote` ga `user` parametrini yuboradi. Bu so'rovda admin bilmaydigan,
taxmin qilib bo'lmaydigan biror qiymat bormi? Yo'q bo'lsa, so'rovni boshqa saytdan yasash mumkin.

## 2-maslahat: avtomatik forma
Hujum sahifasida `action="http://csrf:5000/admin/promote"` bo'lgan yashirin forma yarating va uni JavaScript
bilan avtomatik yuboring (`document.forms[0].submit()`).

## 3-maslahat: GET ham ishlaydimi?
Server parametrni `request.values` dan o'qiydi, ya'ni GET parametrlari ham qabul qilinadi.
`SameSite=Lax` cookie yuqori darajadagi GET navigatsiyada yuboriladi:
`location = "http://csrf:5000/admin/promote?user=..."` sinab ko'ring.
