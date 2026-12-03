# Yangi lab qo'shish

Misol: `09-xxe`, port `8009`, servis nomi `xxe`.

## 1. Papka

Mavjud labdan nusxa oling (masalan, `06-idor`):

```
labs/09-xxe/
├── Dockerfile        # odatda o'zgarishsiz qoladi
├── app/app.py        # ZAIF versiya
├── secure/app.py     # TUZATILGAN versiya (diff kichik va tushunarli bo'lsin)
├── README.md         # Nazariya, Vazifa, Keyin
└── hints.md          # "## 1-maslahat ...", "## 2-maslahat ...", "## 3-maslahat ..."
```

Qoidalar:
- Ilova `0.0.0.0:5000` da tinglaydi.
- `LAB_ID = "09-xxe"` va flag `make_flag(LAB_ID)` orqali hisoblanadi (kodni boshqa labdan oling).
- Holat xotirada yoki `/tmp` da saqlanadi: `reset` hammasini tozalasin.
- Zaif va xavfsiz versiyalarda zaiflik joyiga `# ZAIFLIK:` / `# TUZATILDI:` izohlarini qo'ying.

## 2. `docker-compose.yml`

```yaml
  xxe:
    <<: *lab
    build: ./labs/09-xxe
    profiles: [xxe, all]
    ports:
      - "127.0.0.1:8009:5000"
    environment:
      FLAG_SEED: ${FLAG_SEED:-change-me}
      VARIANT: ${VARIANT:-app}
```

Lab admin botdan foydalansa: `bot` servisining `profiles` ro'yxatiga va `bot/bot.py` dagi `LABS` ga qo'shing (`auth: "cookie"` yoki `"login"`).

## 3. `lab.sh`

`LABS` massiviga qator qo'shing:

```bash
  "09-xxe|xxe|8009|XXE: XML tashqi obyektlar"
```

## 4. `portal/labs.json`

```json
{"id": "09-xxe", "service": "xxe", "port": 8009, "title": "XXE", "category": "Injection", "level": "Oson"}
```

## 5. Tekshirish

```bash
./lab.sh start 09     # flag topiladimi?
./lab.sh secure 09    # hujum endi ishlamaydimi?
```

Yechimni o'qituvchi repo'siga yozing.
