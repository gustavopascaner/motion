#!/bin/bash
# Cierre del video en una sola corrida: render final (placas: render.js · libre: libre.js · bang: bang.js · dibujo: dibujo.py) + mix + QC + historial + timing.
# uso: bash finish.sh <work>        (logs completos en <work>/finish.log; en pantalla solo lo esencial)
# Frena en el primer error (set -e) mostrando las últimas líneas del log.
set -e
W="$(cd "$1" && pwd)"; SK="$(cd "$(dirname "$0")/.." && pwd)"
PY="$SK/.venv/bin/python"; [ -x "$PY" ] || PY=python3
LOG="$W/finish.log"; : > "$LOG"
trap 'c=$?; [ $c = 0 ] || { echo "✗ finish falló (log: $LOG)"; tail -n 12 "$LOG"; }' EXIT
cfg(){ node -e "const c=require('$W/config.json');const v=c['$1'];process.stdout.write(v===undefined?'':String(v))"; }
step(){ echo "== $1" >> "$LOG"; }
MODO="$(cfg modo)"
case "$MODO" in
  libre)  step render; node "$SK/scripts/libre.js" render "$W" >> "$LOG" 2>&1;;
  bang)   step render; node "$SK/scripts/bang.js" render "$W" >> "$LOG" 2>&1;;
  dibujo) step render; "$PY" -I "$SK/scripts/dibujo.py" render "$W" >> "$LOG" 2>&1;;
  *)      step render; node "$SK/scripts/render.js" "$W" >> "$LOG" 2>&1;;
esac
step mix;      "$PY" -I "$SK/scripts/mix.py" "$W" >> "$LOG" 2>&1
OUT="$(cfg out_dir)"; NAME="$(cfg name)"
case "$MODO" in
  libre)  step historial; node "$SK/scripts/libre.js" log "$W" >> "$LOG" 2>&1;;
  bang)   step historial; node "$SK/scripts/bang.js" log "$W" >> "$LOG" 2>&1;;
  dibujo) step historial; "$PY" -I "$SK/scripts/dibujo.py" log "$W" >> "$LOG" 2>&1;;
  *)      step look; node "$SK/scripts/look.js" log "$W" >> "$LOG" 2>&1;;
esac
step timing;   "$PY" -I "$SK/scripts/timing.py" report "$W" > "$W/timing.out" 2>> "$LOG"
echo "MP4: $OUT/$NAME.mp4"
"$PY" -I "$SK/scripts/qc.py" "$W"
step reporte;  "$PY" -I "$SK/scripts/reporte.py" "$W" motion >> "$LOG" 2>&1 || true
head -n 1 "$W/timing.out"
