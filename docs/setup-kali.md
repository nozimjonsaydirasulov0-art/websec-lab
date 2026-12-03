# Kali Linux'da o'rnatish va muammolarni hal qilish

## O'rnatish

```bash
sudo apt update
sudo apt install -y docker.io docker-compose git
sudo systemctl enable --now docker
sudo usermod -aG docker $USER
```

So'ng tizimdan chiqib, qayta kiring (yoki `newgrp docker`). Tekshirish:

```bash
docker run --rm hello-world
```

## Resurslar

- Hamma labs birga ishlaganda taxminan **1.5 GB RAM** kerak bo'ladi (bot Chromium bilan eng kattasi).
  Kali VM'ga kamida 4 GB RAM bering.
- Birinchi `start` image'larni yuklab oladi va yig'adi (~1 GB, internet kerak). Keyingi ishga tushirishlar oflayn ishlaydi.

**Sinfda internet sekin bo'lsa:** o'qituvchi image'larni oldindan tayyorlab, flesh orqali tarqatishi mumkin:

```bash
./lab.sh start all && docker save $(docker images --format '{{.Repository}}' | grep websec-lab) -o websec-lab-images.tar
# talaba kompyuterida:
docker load -i websec-lab-images.tar
```

## Tez-tez uchraydigan muammolar

| Belgi | Yechim |
|-------|--------|
| `permission denied ... docker.sock` | `sudo usermod -aG docker $USER`, keyin qayta login |
| `Cannot connect to the Docker daemon` | `sudo systemctl start docker` |
| `port is already allocated` | Port band. `sudo ss -ltnp \| grep 800` bilan band qilgan dasturni toping |
| `./lab.sh: Permission denied` | `chmod +x lab.sh` yoki `bash lab.sh ...` |
| `$'\r': command not found` | Fayl Windows'da tahrirlangan. Tuzatish: `sed -i 's/\r$//' lab.sh` |
| Admin bot havolani ochmayapti | `./lab.sh logs 01` va `docker compose logs bot` ni tekshiring |
| `docker-compose: profiles` xatosi | Compose versiyasi eski. `sudo apt install docker-compose-plugin` yoki yangilang |
