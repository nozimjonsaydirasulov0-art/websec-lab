#!/usr/bin/env bash
# WebSec Lab boshqaruv skripti.
# Foydalanish: ./lab.sh help
set -euo pipefail
cd "$(dirname "$0")"

# id | compose servisi | port | nomi
LABS=(
  "01-xss-reflected|xss-reflected|8001|Reflected XSS"
  "02-xss-stored|xss-stored|8002|Stored XSS (filtrni aylanib o'tish)"
  "03-sqli-login|sqli-login|8003|SQL Injection: login bypass"
  "04-cmd-injection|cmd-injection|8004|OS Command Injection"
  "05-path-traversal|path-traversal|8005|Path Traversal"
  "06-idor|idor|8006|IDOR: begona ma'lumotlar"
  "07-csrf|csrf|8007|CSRF: admin nomidan so'rov"
  "08-ssrf|ssrf|8008|SSRF: ichki tarmoqqa kirish"
)

c_ok=$'\e[32m'; c_err=$'\e[31m'; c_dim=$'\e[2m'; c_b=$'\e[1m'; c_0=$'\e[0m'
die() { echo "${c_err}Xato:${c_0} $*" >&2; exit 1; }

# --- Docker Compose'ni aniqlash ---
if docker compose version >/dev/null 2>&1; then
  DC=(docker compose)
elif command -v docker-compose >/dev/null 2>&1; then
  DC=(docker-compose)
else
  die "Docker Compose topilmadi. O'rnating: sudo apt install -y docker.io docker-compose"
fi

check_docker() {
  docker info >/dev/null 2>&1 || die "Docker'ga ulanib bo'lmadi. Docker ishlayaptimi? (sudo systemctl start docker)
Agar 'permission denied' bo'lsa: sudo usermod -aG docker \$USER  va qayta login qiling."
}

# 01 | 1 | 01-xss-reflected | xss-reflected  ->  "id|svc|port|title"
resolve() {
  local q="$1" e id svc port title num
  for e in "${LABS[@]}"; do
    IFS='|' read -r id svc port title <<<"$e"
    num="${id%%-*}"
    if [[ "$q" == "$id" || "$q" == "$svc" || "$q" == "$num" || "0$q" == "$num" ]]; then
      echo "$e"; return 0
    fi
  done
  return 1
}

need_lab() {
  [[ $# -ge 1 ]] || die "Lab nomini kiriting. Ro'yxat: ./lab.sh list"
  resolve "$1" || die "'$1' degan lab topilmadi. Ro'yxat: ./lab.sh list"
}

# need_lab natijasini global o'zgaruvchilarga yozadi; xato bo'lsa skriptni to'xtatadi
pick() {
  local info
  info="$(need_lab "$@")" || exit 1
  IFS='|' read -r L_ID L_SVC L_PORT L_TITLE <<<"$info"
}

random_hex() { od -An -tx1 -N16 /dev/urandom | tr -d ' \n'; }

cmd_init() {
  local seed="" student="${USER:-talaba}" force=0
  while [[ $# -gt 0 ]]; do
    case "$1" in
      --seed) seed="${2:-}"; shift 2 ;;
      --name) student="${2:-}"; shift 2 ;;
      --force) force=1; shift ;;
      *) die "Noma'lum parametr: $1" ;;
    esac
  done
  if [[ -f .env && $force -eq 0 ]]; then
    die ".env allaqachon mavjud. Qayta yaratish uchun: ./lab.sh init --force"
  fi
  [[ -n "$seed" ]] || seed="$(random_hex)"
  [[ "$seed" =~ ^[A-Za-z0-9_-]+$ ]] || die "Seed faqat harf, raqam, '-' va '_' dan iborat bo'lishi kerak"
  [[ "$student" =~ ^[A-Za-z0-9_.-]+$ ]] || die "Ism faqat lotin harf/raqamlardan iborat bo'lishi kerak"
  write_env "$seed" "$student"
  echo "${c_ok}✓${c_0} .env yaratildi (talaba: $student). Flaglaringiz shu seed asosida generatsiya qilinadi."
}

# FLAG{ HMAC-SHA256(seed, lab_id)[:20] } — portal ham xuddi shunday tekshiradi
hmac_flag() {
  if command -v python3 >/dev/null 2>&1; then
    python3 -c 'import hmac,hashlib,sys; print("FLAG{"+hmac.new(sys.argv[1].encode(),sys.argv[2].encode(),hashlib.sha256).hexdigest()[:20]+"}")' "$1" "$2"
  elif command -v openssl >/dev/null 2>&1; then
    local h; h="$(printf '%s' "$2" | openssl dgst -sha256 -hmac "$1" | sed 's/^.*= //')"
    echo "FLAG{${h:0:20}}"
  else
    die "Flaglarni hisoblash uchun python3 yoki openssl kerak"
  fi
}

# .env: seed faqat portal va bot uchun; har bir lab faqat o'z FLAG_0x qiymatini oladi
write_env() {
  local seed="$1" student="$2" e id svc port title
  {
    printf 'FLAG_SEED=%s\nSTUDENT=%s\n' "$seed" "$student"
    for e in "${LABS[@]}"; do
      IFS='|' read -r id svc port title <<<"$e"
      printf 'FLAG_%s=%s\n' "${id%%-*}" "$(hmac_flag "$seed" "$id")"
    done
  } > .env
}

env_get() { sed -n "s/^$1=//p" .env | head -n 1; }

ensure_env() {
  if [[ ! -f .env ]]; then cmd_init; return; fi
  # Eski .env yoki yangi lab qo'shilgan bo'lsa: flaglarni seed'dan qayta hisoblash
  local seed student
  seed="$(env_get FLAG_SEED)"; student="$(env_get STUDENT)"
  [[ -n "$seed" ]] || die ".env da FLAG_SEED yo'q. Qayta yaratish: ./lab.sh init --force"
  write_env "$seed" "${student:-talaba}"
}

cmd_list() {
  echo "${c_b}Mavjud labs:${c_0}"
  local e id svc port title
  for e in "${LABS[@]}"; do
    IFS='|' read -r id svc port title <<<"$e"
    printf "  %-20s %-28s http://127.0.0.1:%s\n" "$id" "$title" "$port"
  done
  echo
  echo "Portal: http://127.0.0.1:8000"
}

start_variant() {
  local variant="$1"; shift
  check_docker; ensure_env
  local target="${1:-}"
  if [[ "$target" == "all" ]]; then
    [[ "$variant" == "app" ]] || die "Xavfsiz versiyani bittalab ishga tushiring: ./lab.sh secure <lab>"
    VARIANT=app "${DC[@]}" --profile all up -d --build
    echo "${c_ok}✓${c_0} Barcha labs ishga tushdi."; cmd_list; return
  fi
  local id svc port title
  pick "$@"; id="$L_ID"; svc="$L_SVC"; port="$L_PORT"; title="$L_TITLE"
  VARIANT="$variant" "${DC[@]}" --profile "$svc" up -d --build
  echo
  if [[ "$variant" == "secure" ]]; then
    echo "${c_ok}✓${c_0} $title — ${c_b}XAVFSIZ${c_0} versiya ishga tushdi: http://127.0.0.1:$port"
    echo "${c_dim}  Avvalgi payload'laringizni sinab ko'ring: endi ishlamasligi kerak.${c_0}"
  else
    echo "${c_ok}✓${c_0} $title ishga tushdi: http://127.0.0.1:$port"
  fi
  echo "  Portal (vazifa, maslahat, flag topshirish): http://127.0.0.1:8000/lab/$id"
}

cmd_stop() {
  check_docker
  if [[ "${1:-}" == "all" ]]; then
    "${DC[@]}" --profile all stop; return
  fi
  local id svc port title
  pick "$@"; id="$L_ID"; svc="$L_SVC"; port="$L_PORT"; title="$L_TITLE"
  "${DC[@]}" --profile "$svc" stop "$svc"
  echo "${c_ok}✓${c_0} $title to'xtatildi."
}

cmd_reset() {
  check_docker; ensure_env
  if [[ "${1:-}" == "all" ]]; then
    VARIANT=app "${DC[@]}" --profile all up -d --build --force-recreate
    echo "${c_ok}✓${c_0} Barcha labs boshlang'ich holatga qaytarildi (progress saqlanadi)."; return
  fi
  local id svc port title
  pick "$@"; id="$L_ID"; svc="$L_SVC"; port="$L_PORT"; title="$L_TITLE"
  VARIANT=app "${DC[@]}" --profile "$svc" up -d --build --force-recreate --no-deps "$svc"
  echo "${c_ok}✓${c_0} $title boshlang'ich holatga qaytarildi."
}

cmd_status() { check_docker; "${DC[@]}" --profile all ps; }

cmd_logs() {
  check_docker
  local id svc port title
  pick "$@"; id="$L_ID"; svc="$L_SVC"; port="$L_PORT"; title="$L_TITLE"
  "${DC[@]}" --profile "$svc" logs -f --tail 100 "$svc"
}

cmd_down() {
  check_docker
  "${DC[@]}" --profile all down
  echo "${c_ok}✓${c_0} Hamma konteynerlar o'chirildi (progress saqlanadi)."
}

cmd_clean() {
  check_docker
  local ans
  read -rp "Barcha konteynerlar, image'lar VA progress o'chiriladi. Davom etasizmi? (ha/yo'q) " ans
  [[ "$ans" == "ha" ]] || { echo "Bekor qilindi."; return; }
  "${DC[@]}" --profile all down -v --rmi local
  echo "${c_ok}✓${c_0} Tozalandi."
}

cmd_help() {
  cat <<EOF
${c_b}WebSec Lab${c_0} — yopiq muhitda veb zaifliklarni o'rganish

  ./lab.sh init [--name ism] [--seed S]   Shaxsiy flag seed yaratish (.env)
  ./lab.sh list                           Labs ro'yxati
  ./lab.sh start <lab|all>                Labni ishga tushirish (zaif versiya)
  ./lab.sh secure <lab>                   Xavfsiz (tuzatilgan) versiyani ishga tushirish
  ./lab.sh stop <lab|all>                 To'xtatish
  ./lab.sh reset <lab|all>                Boshlang'ich holatga qaytarish
  ./lab.sh status                         Nima ishlayapti
  ./lab.sh logs <lab>                     Lab loglari
  ./lab.sh down                           Hammasini o'chirish (progress qoladi)
  ./lab.sh clean                          Hammasini, progress bilan, o'chirish

<lab> o'rnida raqam (01 yoki 1), id (01-xss-reflected) yoki qisqa nom (xss-reflected) yozing.
Misol: ./lab.sh start 1
EOF
}

case "${1:-help}" in
  init)   shift; cmd_init "$@" ;;
  list)   cmd_list ;;
  start)  shift; start_variant app "$@" ;;
  secure) shift; start_variant secure "$@" ;;
  stop)   shift; cmd_stop "$@" ;;
  reset)  shift; cmd_reset "$@" ;;
  status) cmd_status ;;
  logs)   shift; cmd_logs "$@" ;;
  down)   cmd_down ;;
  clean)  cmd_clean ;;
  help|-h|--help) cmd_help ;;
  *) die "Noma'lum buyruq: $1 (yordam: ./lab.sh help)" ;;
esac
