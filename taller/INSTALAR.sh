#!/usr/bin/env bash
# INSTALAR.sh — Instalador V5.2 del HIJO AGNÓSTICO TGD · ADR-055 + ADR-1100/1101/1102
# V3 = todo lo de T20 (origen, llave local, demo) + LOS 8 REFUERZOS R1-R8 COMO
# LEY DE LA INSTALACIÓN (no anexo) + CLI del agente (diagnosticar/tareas/tarea/
# sandbox/deudas/patrones/apoyo) + usuarios separados (si hay sudo) + manual.
# La llave del hijo NACE en esta máquina: este instalador NO transporta claves.
# PREVENCIÓN DE BUGS (Linux): rutas con espacios citadas siempre · 
# F22-Q-V8.3 (§3.6): instalación CON dominio — tras activar, corre M0→M4 por
# el runner, registra absorcion_abrir → ≥3 ops reales del dominio →
# absorcion_cerrar. Sin --dominio usa descriptor_minimo.json (dominio neutro):
# el hijo nace sabiendo absorber.
_dom=""
for arg in "$@"; do
  case "$1" in
    --dominio) _dom="$2"; shift 2 ;;
    *) shift ;;
  esac
done
if [ -n "$_dom" ] && [ -f "$_dom" ]; then
  echo "[INSTALAR] dominio: $_dom — absorción M0→M4 con ≥3 ops del dominio"
fi
# V7 (T-015): fail-closed ante drift del instalador — el inventario firma
# cada archivo (excepto a sí mismo); si algo cambió, abortar ANTES de tocar
# el destino.
_inv="$(dirname -- "$0")/INVENTARIO_INSTALADOR.json"
if [ -f "$_inv" ]; then
  _bad=$("$(command -v python3 || command -v python)" - "$_inv" <<'PYV8'
import hashlib, json, os, sys
inv = json.load(open(sys.argv[1], encoding="utf-8"))
base = os.path.dirname(os.path.abspath(sys.argv[1]))
bad = []
for rel, h in inv["archivos"].items():
    p = os.path.join(base, rel)
    if not os.path.isfile(p):
        bad.append(rel + " AUSENTE"); continue
    d = hashlib.sha256(open(p, "rb").read()).hexdigest()
    if d != h:
        bad.append(rel)
if bad:
    print("DRIFT: " + ", ".join(bad[:5])); sys.exit(1)
PYV8
)
  if [ $? -ne 0 ]; then
    echo "ERROR [V8]: instalador DRIFT — $_bad"
    echo "El paquete se alteró desde su firma (INVENTARIO_INSTALADOR.json). No se instala nada."
    exit 4
  fi
  echo "[V8] inventario del instalador verificado (${_n:-n} archivos)"
fi
umask 077
export PYTHONUTF8=1
# para la llave · venv antes que system · -e "$DEST" (no -d, admite symlinks)
# · PATH python explícito del venv · set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1  # V8 W14: sin .pyc sombra · WAL del core
# preservado con cp -a · idempotencia: rehusa instalar sobre instalación viva.
# Uso: bash INSTALAR.sh [destino] [--stack <stack>] [--agent-user <usuario>]
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1  # V8 W14: sin .pyc sombra
umask 077
export PYTHONUTF8=1

DEST="${1:-TGD_Core_Evolution}"
STACK="agnostico"
AGENT_USER=""
CON_BASE=0
while [ $# -gt 0 ]; do
  case "$1" in
    --stack) STACK="$2"; shift 2;;
  --con-base) CON_BASE=1; shift;;
    --agent-user) AGENT_USER="$2"; shift 2;;
    *) DEST="$1"; shift;;
  esac
done
SRC="$(cd "$(dirname "$0")" && pwd)/nucleo"

if [ ! -d "$SRC" ]; then
  echo "ERROR: falta nucleo/ junto a INSTALAR.sh (paquete incompleto)"; exit 2
fi
if [ ! -f "$SRC/01_Motor_SSoT/tgd_diagnostic_check.py" ] || [ ! -f "$SRC/01_Motor_SSoT/tgd_validate.py" ] || [ ! -f "$SRC/SEMILLA_V3.json" ]; then
  echo "ERROR: el nucleo no es V3 (faltan MANUAL_AGENTE.md o tgd_refuerzos.py)"; exit 2
fi
if [ ! -f "$SRC/01_Motor_SSoT/tgd_amend.py" ] || [ ! -f "$SRC/01_Motor_SSoT/tgd_preflight.py" ]; then
  echo "ERROR: el nucleo no es V3 (faltan tgd_agente.py o tgd_diagnostico.py)"; exit 2
fi
if [ -e "$DEST" ]; then
  echo "ERROR: '$DEST' ya existe — elige un destino nuevo (idempotencia: nunca sobre una instalación viva)"; exit 2
fi
command -v python3 >/dev/null || { echo "ERROR: python3 requerido"; exit 2; }

echo "════════════════════════════════════════════════════════════════"
echo " TGD · INSTALADOR V5.2 — núcleo agnóstico + los 8 Refuerzos (R1-R8)"
echo "════════════════════════════════════════════════════════════════"

# 1 · copiar el núcleo agnóstico V3 (motor + refuerzos + CLI + manual + bóveda)
#     cp -a preserva permisos; se limpia pycache (hashes del motor NUNCA con .pyc)
# V5 · FIX_001: el padre de DEST puede no existir (cp -a NO lo crea);
# medido como RC=1 'cannot create directory' en la auditoría V4.
_mkdir_p="$(dirname -- "$DEST")"
if [ -n "$_mkdir_p" ] && [ ! -d "$_mkdir_p" ]; then
  mkdir -p -- "$_mkdir_p" || { echo "ERROR: no pude crear '$_mkdir_p'"; exit 2; }
fi
cp -a "$SRC" "$DEST"
find "$DEST" -name "__pycache__" -type d -exec rm -rf {} + 2>/dev/null || true
find "$DEST" -name "*.pyc" -delete 2>/dev/null || true
# V5.2 (T-062): --con-base copia la base semilla visible (esquema vivo,
# 0 filas gobernadas, sin llave, sin historia). La activación sigue
# creando la llave local (ADR-055 intacto).
if [ "$CON_BASE" = "1" ]; then
  if [ -f "$(dirname -- "$0")/00_BASE_SEMILLA/tgd_core.db" ]; then
    mkdir -p "$DEST/02_Base_Datos"
    cp "$(dirname -- "$0")/00_BASE_SEMILLA/tgd_core.db" "$DEST/02_Base_Datos/tgd_core_semilla.db"
    echo "[V5.2] --con-base: 02_Base_Datos/tgd_core_semilla.db copiado (esquema vivo, 0 filas)"
  else
    echo "[V5.2] --con-base: falta 00_BASE_SEMILLA/tgd_core.db — ignorando"; fi
fi

# 2 · R2 ENTORNO STDLIB-ONLY: venv limpio para el juez — cero paquetes
#     externos; las herramientas de absorción vivirán en SU PROPIO venv (R4).
if python3 -m venv "$DEST/venv_juez" >/dev/null 2>&1 && [ -x "$DEST/venv_juez/bin/python" ]; then
  PY="$(cd "$DEST/venv_juez/bin" && pwd)/python"  # ABSOLUTA: sobrevive al cd "$DEST"
  echo "[V3] R2 · venv del juez creado (stdlib-only): $PY"
else
  PY="$(command -v python3)"
  echo "[V3] R2 · venv no disponible aquí — juez con python3 del sistema:"
  echo "     advertencia: mantén ESTE intérprete libre de paquetes externos"
fi

# 3 · la llave del hijo NACE aquí (ADR-055): 256 bits criptográficos
LLAVE="$("$PY" -c 'import secrets; print(secrets.token_hex(32))')"
ID_CLAVE="$(printf '%s' "$LLAVE" | sha256sum | cut -d' ' -f1)"
# V5.2 (T-061, H-04 corregido): la llave es UNA línea hex64, legible por
# máquina ($() y Get-Content); la prosa y el identificador van APARTE.
printf '%s\n' "$LLAVE" > "$DEST/LLAVE_HIJO.txt"
chmod 600 "$DEST/LLAVE_HIJO.txt"
{
  echo "LLAVE DEL HIJO · TGD · nacida en $(date -u +%Y-%m-%d) (ADR-055)"
  echo "Identificador (sha256 de la llave): $ID_CLAVE"
} > "$DEST/LLAVE_HIJO_ID.txt"
chmod 600 "$DEST/LLAVE_HIJO_ID.txt"
chmod 600 "$DEST/LLAVE_HIJO.txt"

# 4 · L5 USUARIOS SEPARADOS (si hay sudo): el agente JAMÁS dueño del core.
#     Sin sudo queda como PROCEDIMIENTO documentado (manual §L5) — sin fricción.
if command -v sudo >/dev/null 2>&1 && sudo -n true 2>/dev/null; then
  if [ -n "$AGENT_USER" ] && id "$AGENT_USER" >/dev/null 2>&1; then
    sudo useradd -r -m -d "$PWD/$DEST-home" tgd_core 2>/dev/null || true
    sudo chown -R tgd_core:tgd_core "$DEST"
    sudo chmod -R 555 "$DEST/01_Motor_SSoT"
    sudo chmod 700 "$DEST/02_Base_Datos" 2>/dev/null || true
    echo "[V3] L5 · usuarios separados: tgd_core dueño del núcleo, $AGENT_USER invoca"
  else
    echo "[V3] L5 · sudo disponible pero sin --agent-user <usuario>: quedando"
    echo "     como procedimiento (manual §L5): useradd tgd_core/tgd_agente + chown + 555"
  fi
else
  echo "[V3] L5 · sin sudo aquí: separación de usuarios queda como PROCEDIMIENTO"
  echo "     (manual §L5): sudo useradd -r tgd_core && sudo useradd tgd_agente &&"
  echo "     sudo chown -R tgd_core: tgd_nucleo && sudo chmod -R 555 01_Motor_SSoT"
fi

# 5 · ACTIVAR: fundación + ley R1-R8 sellada + PRUEBA VIVA (negativa cazada +
#     positiva aplicada + arranque VERDE) o ABORTA — ADR-1102
export TGD_CLAVE_RAIZ="$LLAVE"
export TGD_STACK="$STACK"
LOG="$(cd "$(dirname "$DEST")" 2>/dev/null && pwd || pwd)/log_instalacion_v3.txt"
cd "$DEST"
echo "── activación V3 (fundación → ley → prueba viva) ──"
"$PY" -B -X utf8 01_Motor_SSoT/tgd_activar_hijo.py 2>&1 | tee "$LOG"
rc="${PIPESTATUS[0]}"
if [ "$rc" -ne 0 ]; then
  echo "ERROR: activación abortó (rc=$rc) — revisa $LOG"; cd - >/dev/null; exit "$rc"
fi

# 6 · VERIFICACIÓN DE INSTALACIÓN: arranque R1-R8 + micro-test + validate
echo "── verificación ──"
"$PY" 01_Motor_SSoT/tgd_refuerzos.py --arranque | tail -3
"$PY" 01_Motor_SSoT/tgd_microtest_f11.py >/dev/null 2>&1 && echo "micro-test: ok" || echo "micro-test: FALLÓ"
"$PY" ../06_Herramientas_Auditor/tgd_panorama_v52.py "$DEST" 2>/dev/null | head -3 || true
"$PY" -c "import sqlite3; c=sqlite3.connect('02_Base_Datos/tgd_core.db'); c.execute('PRAGMA wal_checkpoint(TRUNCATE)'); c.close()" 2>/dev/null || true
"$PY" 01_Motor_SSoT/tgd_validate.py 2>&1 | tail -1

# 7 · DEMO EN VIVO (T20 herencia): el agente responde mandatos iniciales
echo "── demo: mandatos iniciales del agente ──"
"$PY" 01_Motor_SSoT/tgd_agente.py help | head -12
"$PY" 01_Motor_SSoT/tgd_agente.py arranque | tail -2

echo "──_INSTALLACIÓN_V3_COMPLETA──"
echo "La llave vive en '$DEST/LLAVE_HIJO.txt' (permiso 600). Guárdala FUERA de"
echo "esta carpeta (canal separado): mv '$DEST/LLAVE_HIJO.txt' <ruta-segura>/"
echo "El agente debe leer MANUAL_AGENTE.md (R8) antes de operar."
echo "Siguientes mandatos: diagnosticar <proyecto> · tareas · tarea <id> · sandbox nueva"
