#!/usr/bin/env bash
# Yamalı hbbs'yi çalışan bir üyelik servisine karşı sınar.
# Kullanım: sinama.sh <hbbs> <deneme> <üyelik-adresi> <sır> <üye-anahtarı>
set -euo pipefail
hbbs=$(realpath "$1"); deneme=$(realpath "$2"); servis=$3; sir=$4; uye=$5
k=$(mktemp -d); cd "$k"
baslat() { # zorunlu adres
  env UYELIK_ZORUNLU="$1" UYELIK_ADRES="$2" UYELIK_SIR="$sir" RUST_LOG=info "$hbbs" -p 31116 >>hbbs.log 2>&1 & p=$!
  for _ in $(seq 50); do [ -s id_ed25519.pub ] && grep -q "Listening on websocket" hbbs.log && break; sleep .2; done; sleep 1
}
durdur() { kill $p; wait $p 2>/dev/null || true; : > hbbs.log; }
trap 'kill $p 2>/dev/null || true' EXIT
sonuc=0
for kip in "uyeliksiz N $servis/ic/dogrula" "zorunlu Y $servis/ic/dogrula" "kapali-servis Y http://127.0.0.1:9/ic/dogrula"; do
  set -- $kip; echo "== $1"; baslat "$2" "$3"
  "$deneme" 127.0.0.1:31116 "$(cat id_ed25519.pub)" "$uye" "$1" || { sonuc=1; tail -20 hbbs.log; }
  durdur
done
if UYELIK_ZORUNLU=Y UYELIK_SIR=kisa timeout 5 "$hbbs" -p 31116 >/dev/null 2>&1; then :; elif [ $? = 124 ]; then echo "KALDI eksik ayarla başlamamalı"; sonuc=1; else echo "GEÇTİ eksik ayarla başlamaz"; fi
exit $sonuc
