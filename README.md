# WebSec Lab

Veb ilovalardagi zaifliklarni **yopiq muhitda**, amaliy tarzda o'rganish uchun laboratoriya.
Har bir zaiflik o'z Docker konteynerida ishlaydi va faqat sizning kompyuteringizda
(`127.0.0.1`) ochiladi.

> ⚠️ **Ogohlantirish.** Bu yerdagi ilovalar ataylab zaif qilib yozilgan. Ularni internetga yoki
> umumiy tarmoqqa chiqarmang. O'rgangan usullarni egasining yozma ruxsatisiz real tizimlarda qo'llash
> qonunga zid. Batafsil: [docs/safety.md](docs/safety.md).

## Labs

| # | Lab | Turkum | Daraja | Port |
|---|-----|--------|--------|------|
| 01 | Reflected XSS | XSS | Oson | 8001 |
| 02 | Stored XSS (filtrni aylanib o'tish) | XSS | O'rta | 8002 |
| 03 | SQL Injection: login bypass | Injection | Oson | 8003 |
| 04 | OS Command Injection | Injection | Oson | 8004 |
| 05 | Path Traversal | Fayl tizimi | Oson | 8005 |
| 06 | IDOR: begona ma'lumotlar | Access control | Oson | 8006 |
| 07 | CSRF: admin nomidan so'rov | Sessiya | O'rta | 8007 |
| 08 | SSRF: ichki tarmoqqa kirish | Server | O'rta | 8008 |

Har bir labda quyidagilar bor:
- `README.md`: nazariya va vazifa
- `hints.md`: 3 bosqichli maslahatlar (portalda ketma-ket ochiladi)
- `app/`: **zaif** kod
- `secure/`: **tuzatilgan** kod (ikkalasini `diff` bilan solishtiring)
- Flag `FLAG{...}`: topib, portalga topshirasiz

## Tez boshlash (Kali Linux)

**1. Docker o'rnatish** (bir marta):

```bash
sudo apt update && sudo apt install -y docker.io docker-compose git
sudo systemctl enable --now docker
sudo usermod -aG docker $USER      # keyin tizimdan chiqib, qayta kiring
```

**2. Repo'ni yuklab olish:**

```bash
git clone <REPO_URL> websec-lab
cd websec-lab
chmod +x lab.sh
```

**3. Shaxsiy seed yaratish** (flaglaringiz boshqalarnikidan farq qiladi):

```bash
./lab.sh init --name ali_valiyev
```

**4. Labni ishga tushirish:**

```bash
./lab.sh start 01        # yoki: ./lab.sh start all
```

**5. Brauzerda portalni oching:** http://127.0.0.1:8000

U yerda vazifa, maslahatlar, labga havola va flag topshirish formasi bor.

## Buyruqlar

| Buyruq | Vazifasi |
|--------|----------|
| `./lab.sh list` | Labs ro'yxati |
| `./lab.sh start <lab\|all>` | Zaif versiyani ishga tushirish |
| `./lab.sh secure <lab>` | Xavfsiz versiyani ishga tushirish (payload ishlamasligini tekshirish) |
| `./lab.sh stop <lab\|all>` | To'xtatish |
| `./lab.sh reset <lab\|all>` | Boshlang'ich holatga qaytarish (buzilgan bo'lsa) |
| `./lab.sh status` | Nima ishlayapti |
| `./lab.sh logs <lab>` | Server loglari |
| `./lab.sh down` | Hammasini o'chirish (progress saqlanadi) |
| `./lab.sh clean` | Hammasini o'chirish, progress bilan birga |

`<lab>` o'rnida `01`, `1`, `01-xss-reflected` yoki `xss-reflected` yozish mumkin.

## Ish tartibi (har bir lab uchun)

1. Portalda lab sahifasini o'qing (nazariya va vazifa).
2. Labni oching, zaiflikni toping va isbotlang (Burp Suite, DevTools, curl, sqlmap).
   Burp'ni sozlash va har bir lab uchun vositalar: [docs/burp.md](docs/burp.md).
3. Flag'ni oling va portalga topshiring.
4. `./lab.sh secure <lab>`: o'sha hujum xavfsiz versiyada ishlamasligini ko'ring.
5. `diff labs/<lab>/app/app.py labs/<lab>/secure/app.py`: tuzatish qanday qilinganini o'rganing.

## Arxitektura

```
Kali (brauzer, Burp, sqlmap)
  │ 127.0.0.1:8000  portal: vazifalar, flag tekshirish, collector, exploit server
  │ 127.0.0.1:8001… labs
  ▼
Docker tarmog'i "labnet"
  ├─ portal        (/c: XSS collector, /exploit: CSRF hujum sahifasi)
  ├─ bot           headless Chromium, admin rolida (XSS va CSRF labs)
  ├─ xss-reflected, xss-stored, sqli-login, cmd-injection, path-traversal, idor, csrf
  └─ ssrf ──> Docker tarmog'i "internal" (internal: true) ──> internal-api (tashqaridan yopiq)
```

- Har bir lab alohida konteyner. Biri buzilsa, boshqalariga ta'sir qilmaydi.
- Konteynerlar root bo'lmagan foydalanuvchi bilan, xotira va jarayonlar soni cheklangan holda ishlaydi.
- Lablar holatini xotirada saqlaydi: `reset` qilinsa, hammasi tozalanadi.

## O'qituvchi uchun

- Yangi lab qo'shish: [docs/adding-a-lab.md](docs/adding-a-lab.md)
- Seed tarqatish va flaglarni tekshirish: [docs/instructor.md](docs/instructor.md)
- Kali'da muammolar: [docs/setup-kali.md](docs/setup-kali.md)

## Litsenziya

Faqat ta'lim maqsadida foydalanish uchun.
