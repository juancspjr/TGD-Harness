# INSTALAR.ps1 — Instalador V6 del HIJO AGNÓSTICO TGD · ADR-055 + ADR-1100/1101/1102
# V3 = todo lo de T20 (origen, llave local, demo) + LOS 8 REFUERZOS R1-R8 COMO
# LEY DE LA INSTALACIÓN (no anexo) + CLI del agente + manual. En Windows la
# separación de usuarios (L5) es procedimiento (cuenta dedicada para el core).
# La llave del hijo NACE en esta máquina: este instalador NO transporta claves.
# PREVENCIÓN DE BUGS (Windows): -ExecutionPolicy Bypass al invocar · UTF-8 con
# BOM en scripts y specs (Out-File utf8) · rutas Join-Path (nunca con '/' suelta)
# · python launcher: probar python3, python, py -3 en ese orden · UTF8 en consola
# [Console]::OutputEncoding · idempotencia: rehusa instalar sobre destino vivo.
# Uso:
#   powershell -ExecutionPolicy Bypass -File INSTALAR.ps1 [-Destino <carpeta>] [-Stack <stack>]
param([string]$Destino = "TGD_Core_Evolution", [string]$Stack = "agnostico")
$ErrorActionPreference = "Stop"
try { [Console]::OutputEncoding = [System.Text.Encoding]::UTF8 } catch {}

$Src = Join-Path $PSScriptRoot "nucleo"

if (-not (Test-Path $Src)) { Write-Host "ERROR: falta nucleo/ junto a INSTALAR.ps1"; exit 2 }
if (-not (Test-Path (Join-Path $Src "MANUAL_AGENTE.md")) -or
    -not (Test-Path (Join-Path $Src "01_Motor_SSoT\tgd_refuerzos.py"))) {
    Write-Host "ERROR: el nucleo no es V3 (faltan MANUAL_AGENTE.md o tgd_refuerzos.py)"; exit 2 }
if (-not (Test-Path (Join-Path $Src "01_Motor_SSoT\tgd_agente.py")) -or
    -not (Test-Path (Join-Path $Src "01_Motor_SSoT\tgd_diagnostico.py"))) {
    Write-Host "ERROR: el nucleo no es V3 (faltan tgd_agente.py o tgd_diagnostico.py)"; exit 2 }
if (Test-Path $Destino) {
    Write-Host "ERROR: $Destino ya existe — elige un destino nuevo (idempotencia)"; exit 2 }

# python launcher: python3 → python → py -3 (prevención del bug del launcher)
$py = $null
foreach ($candidato in @("python3", "python", "py")) {
    $cmd = Get-Command $candidato -ErrorAction SilentlyContinue
    if ($cmd) { $py = $candidato; break }
}
if (-not $py) { Write-Host "ERROR: python requerido (python3/python/py)"; exit 2 }
if ($py -eq "py") { $py = "py -3" }

Write-Host "════════════════════════════════════════════════════════════════"
Write-Host " TGD · INSTALADOR V5.2 — núcleo agnóstico + los 8 Refuerzos (R1-R8)"
Write-Host "════════════════════════════════════════════════════════════════"

# 1 · copiar el núcleo agnóstico V3 (motor + refuerzos + CLI + manual + bóveda)
# V5 · FIX_001: el padre de $Destino puede no existir (Copy-Item NO lo crea)
$_mkdir_p = Split-Path -Parent $Destino
if ($_mkdir_p -and -not (Test-Path $_mkdir_p)) {
  New-Item -ItemType Directory -Path $_mkdir_p -Force | Out-Null }
Copy-Item -Recurse $Src $Destino
Get-ChildItem $Destino -Recurse -Directory -Filter "__pycache__" |
    Remove-Item -Recurse -Force -ErrorAction SilentlyContinue
Get-ChildItem $Destino -Recurse -Filter "*.pyc" |
    Remove-Item -Force -ErrorAction SilentlyContinue

# 2 · R2 ENTORNO STDLIB-ONLY: venv limpio para el juez (cero paquetes
#     externos); las herramientas de absorción viven en SU PROPIO venv (R4).
$Venv = Join-Path $Destino "venv_juez"
try { & $py -m venv $Venv 2>$null } catch {}
$PyJuez = $py
if (Test-Path (Join-Path $Venv "Scripts\python.exe")) {
    $PyJuez = Join-Path $Venv "Scripts\python.exe"
    Write-Host "[V3] R2 · venv del juez creado (stdlib-only): $PyJuez"
} else {
    Write-Host "[V3] R2 · venv no disponible — juez con python del sistema:"
    Write-Host "     mantén ESTE intérprete libre de paquetes externos (tree_sitter etc.)"
}

# 3 · la llave del hijo NACE aquí (ADR-055): 256 bits criptográficos
$bytes = New-Object byte[] 32
[System.Security.Cryptography.RandomNumberGenerator]::Create().GetBytes($bytes)
$Llave = ([System.BitConverter]::ToString($bytes)).Replace("-", "").ToLower()
$sha = [System.Security.Cryptography.SHA256]::Create()
$hash = ([System.BitConverter]::ToString(
    $sha.ComputeHash([System.Text.Encoding]::UTF8.GetBytes($Llave)))).Replace("-", "").ToLower()
$LlaveTxt = Join-Path $Destino "LLAVE_HIJO.txt"
@"
LLAVE DEL HIJO · TGD núcleo agnóstico V3 · nacida en $(Get-Date -AsUTC -Format "yyyy-MM-dd")
Esta llave nació en ESTA máquina al instalar (ADR-055): no viajó en ningún zip.
Identificador (sha256 de la llave): $hash
export TGD_CLAVE_RAIZ=$Llave
"@ | Out-File -Encoding utf8 $LlaveTxt
icacls $LlaveTxt /inheritance:r /grant:r "$($env:USERNAME):F" | Out-Null

# 4 · L5 USUARIOS SEPARADOS: en Windows queda como PROCEDIMIENTO documentado
#     (cuenta de servicio dedicada para el core; el agente JAMÁS dueño).
Write-Host "[V3] L5 · procedimiento Windows (manual §L5): cuenta dedicada tgd_core"
Write-Host "     para poseer el núcleo + agente bajo identidad separada; icacls ya"
Write-Host "     restringe la llave al usuario que instala."

# 5 · ACTIVAR: fundación + ley R1-R8 sellada + PRUEBA VIVA (negativa cazada +
#     positiva aplicada + arranque VERDE) o ABORTA — ADR-1102
$env:TGD_CLAVE_RAIZ = $Llave
$env:TGD_STACK = $Stack
$LogInst = Join-Path (Get-Location) "log_instalacion_v3.txt"
Push-Location $Destino
Write-Host "── activación V3 (fundación → ley → prueba viva) ──"
& $PyJuez "01_Motor_SSoT\tgd_activar_hijo.py" 2>&1 | Tee-Object -FilePath $LogInst
if ($LASTEXITCODE -ne 0) {
    Pop-Location
    Write-Host "ERROR: activación abortó (rc=$LASTEXITCODE) — revisa $LogInst"
    exit $LASTEXITCODE
}
Pop-Location

# 6 · VERIFICACIÓN DE INSTALACIÓN: arranque R1-R8 + micro-test
Write-Host "── verificación ──"
& $PyJuez (Join-Path $Destino "01_Motor_SSoT\tgd_refuerzos.py") --arranque |
    Select-Object -Last 3
& $PyJuez (Join-Path $Destino "01_Motor_SSoT\tgd_microtest_f11.py") |
    Select-Object -Last 2

# 7 · DEMO EN VIVO (T20 herencia): el agente responde mandatos iniciales
Write-Host "── demo: mandatos iniciales del agente ──"
& $PyJuez (Join-Path $Destino "01_Motor_SSoT\tgd_agente.py") help |
    Select-Object -First 12
& $PyJuez (Join-Path $Destino "01_Motor_SSoT\tgd_agente.py") arranque |
    Select-Object -Last 2

Write-Host "──_INSTALLACIÓN_V3_COMPLETA──"
Write-Host "La llave vive en $LlaveTxt (ACL restringida). Muévela FUERA (canal separado):"
Write-Host "  Move-Item $LlaveTxt <ruta-segura>\LLAVE_HIJO_TGD.txt"
Write-Host "El agente debe leer MANUAL_AGENTE.md (R8) antes de operar."
Write-Host "Siguientes mandatos: diagnosticar <proyecto> · tareas · tarea <id> · sandbox nueva"
