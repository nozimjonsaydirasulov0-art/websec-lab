# Burp Suite bilan ishlash

Labs brauzerda ochiladi, so'rovlar esa Burp Suite orqali ushlanib, o'zgartiriladi.
Kali'da Burp Suite Community oldindan o'rnatilgan.

## 1. Eng oson yo'l: Burp'ning o'z brauzeri

1. Terminalda `burpsuite` → **Temporary project** → **Use Burp defaults** → **Start Burp**.
2. **Proxy → Intercept → Open browser**.
3. Shu brauzerda http://127.0.0.1:8000 (portal) va lab manzillarini oching.

Bu brauzer Burp'ga allaqachon ulangan va `127.0.0.1` so'rovlarini ham proxy orqali o'tkazadi.

## 2. Firefox bilan

> ⚠️ Firefox sukut bo'yicha `localhost` / `127.0.0.1` so'rovlarini proxy'ga **yubormaydi**.

1. `about:config` → `network.proxy.allow_hijacking_localhost` = `true`
2. **Settings → Network Settings → Manual proxy**: `127.0.0.1`, port `8080`
   (yoki FoxyProxy kengaytmasi).
3. Labs `http` da ishlaydi, shuning uchun Burp sertifikati shart emas.

**Tekshirish:** http://127.0.0.1:8001 ni oching. So'rov **Proxy → HTTP history** da ko'rinishi kerak.

## 3. Asosiy ish tartibi

1. **Intercept off** holatida saytni oddiy foydalanuvchi kabi aylanib chiqing. Hamma so'rovlar HTTP history'ga tushadi.
2. Qiziq so'rovni tanlang → o'ng tugma → **Send to Repeater** (`Ctrl+R`).
3. Repeater'da parametrni o'zgartiring → **Send** → javobni (Response) o'rganing.
4. Flag topilgach, portalga topshiring.
5. `./lab.sh secure <lab>` → o'sha so'rovni Repeater'da qayta yuboring: endi ishlamasligi kerak.

## 4. Lablar bo'yicha vositalar

| Lab | Vosita | Nimaga e'tibor berish kerak |
|---|---|---|
| 01 Reflected XSS | Repeater | `q` parametri javobda qanday ko'rinishda qaytadi |
| 02 Stored XSS | Proxy → Intercept, Repeater | Filtr nimani o'chiradi, nimani qoldiradi |
| 03 SQLi | Repeater, `sqlmap` | `'` belgisi qanday xato chiqaradi |
| 04 Command Injection | Repeater | `host` parametri qanday buyruqqa qo'shiladi |
| 05 Path Traversal | Repeater | `file` parametri va xato xabaridagi yo'l |
| 06 IDOR | Intruder (Sniper) | `/api/notes/§1§`: 1–20 raqamlar, javob uzunliklarini solishtiring |
| 07 CSRF | HTTP history + portal Exploit server | `/admin/promote` so'rovida taxmin qilib bo'lmaydigan qiymat bormi? |
| 08 SSRF | Repeater | `url` parametriga ichki manzillar berish |

**Community versiya:** Intruder sekinlashtirilgan (labs uchun yetarli), CSRF PoC generator esa faqat Pro'da bor.
CSRF hujum sahifasini qo'lda yozish o'rganish uchun foydaliroq.

## 5. Foydali sozlamalar

- **Proxy → HTTP history → Filter**: *Show only in-scope items*. **Target → Scope** ga `http://127.0.0.1` ni qo'shing.
- Repeater'da **Ctrl+U** belgilangan matnni URL-encode qiladi, **Ctrl+Shift+U** esa decode qiladi.
- **Decoder** tabi Base64, URL va HTML kodlashlar uchun.
