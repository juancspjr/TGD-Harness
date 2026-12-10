# TGD · instalador V8 del HIJO AGNOSTICO (Windows)
# Dos modos, un comando:
#   - fresco (default): fundacion + semilla + prueba viva; el hijo nace aqui.
#   - -Restaurar: copia el estado evolucionado incluido (sin llave), crea una
#     llave NUEVA en esta maquina y re-firma el manifiesto; luego valida 53/53.
# No transporta claves. No instala sobre un destino vivo.
# Uso:
#   powershell -ExecutionPolicy Bypass -File INSTALAR.ps1 [-Destino <carpeta>] [-Stack <stack>] [-Restaurar]
param(
  [string]$Destino = "TGD_Core_Evolution",
  [string]$Stack = "agnostico",
  [switch]$Restaurar
)
$ErrorActionPreference = "Stop"
try { [Console]::OutputEncoding = [System.Text.Encoding]::UTF8 } catch {}

$Src = Join-Path $PSScriptRoot "nucleo"
if (-not (Test-Path $Src)) { Write-Host "ERROR: falta nucleo/ junto a INSTALAR.ps1"; exit 2 }
foreach ($req in @("MANUAL_AGENTE.md", "SEMILLA_V3.json", "01_Motor_SSoT\tgd_activar_hijo.py", "01_Motor_SSoT\tgd_refuerzos.py")) {
  if (-not (Test-Path (Join-Path $Src $req))) { Write-Host "ERROR: el nucleo no contiene $req"; exit 2 }
}
if ($Restaurar -and -not (Test-Path (Join-Path $Src "restore\02_Base_Datos\tgd_core.db"))) {
  Write-Host "ERROR: -Restaurar exige nucleo\restore\02_Base_Datos\tgd_core.db"; exit 2
}
if (Test-Path $Destino) { Write-Host "ERROR: $Destino ya existe; elige un destino nuevo (idempotencia)"; exit 2 }

$py = $null
foreach ($c in @("python", "python3", "py")) {
  $cmd = Get-Command $c -ErrorAction SilentlyContinue
  if ($cmd) { $py = $c; break }
}
if (-not $py) { Write-Host "ERROR: python requerido (python/python3/py)"; exit 2 }
if ($py -eq "py") { $py = "py -3" }

Write-Host "================================================================"
Write-Host " TGD · instalador V8 · nucleo agnostico + frontend gobernado"
Write-Host (" modo: " + $(if ($Restaurar) { "RESTAURAR estado 53/53" } else { "FRESCO (semilla)" }))
Write-Host "================================================================"

$parent = Split-Path -Parent $Destino
if ($parent -and -not (Test-Path $parent)) { New-Item -ItemType Directory -Path $parent -Force | Out-Null }
Copy-Item -Recurse $Src $Destino
Get-ChildItem $Destino -Recurse -Directory -Filter "__pycache__" | Remove-Item -Recurse -Force -ErrorAction SilentlyContinue
Get-ChildItem $Destino -Recurse -Filter "*.pyc" | Remove-Item -Force -ErrorAction SilentlyContinue

$Venv = Join-Path $Destino "venv_juez"
try { & $py -m venv $Venv 2>$null } catch {}
$PyJuez = $py
if (Test-Path (Join-Path $Venv "Scripts\python.exe")) {
  $PyJuez = Join-Path $Venv "Scripts\python.exe"
  Write-Host "[V8] venv del juez creado: $PyJuez"
}

$bytes = New-Object byte[] 32
[System.Security.Cryptography.RandomNumberGenerator]::Create().GetBytes($bytes)
$Llave = ([System.BitConverter]::ToString($bytes)).Replace("-", "").ToLower()
$sha = [System.Security.Cryptography.SHA256]::Create()
$hash = ([System.BitConverter]::ToString($sha.ComputeHash([System.Text.Encoding]::UTF8.GetBytes($Llave)))).Replace("-", "").ToLower()
$LlaveTxt = Join-Path $Destino "LLAVE_HIJO.txt"
$lines = @(
  "LLAVE DEL HIJO - TGD nucleo agnostico V8",
  "Esta llave nacio en ESTA maquina al instalar (ADR-055): no viajo en ningun zip.",
  "Identificador (sha256 de la llave): $hash",
  "export TGD_CLAVE_RAIZ=$Llave"
)
$lines | Out-File -Encoding ascii $LlaveTxt
$Grant = $env:USERNAME + ":F"
icacls $LlaveTxt /inheritance:r /grant:r $Grant | Out-Null
Write-Host "[V8] llave creada en $LlaveTxt (ACL restringida)"

$env:TGD_CLAVE_RAIZ = $Llave
$env:TGD_STACK = $Stack
$env:TGD_RAIZ = $Destino

if ($Restaurar) {
  Copy-Item -Force (Join-Path $Destino "restore\02_Base_Datos\*") (Join-Path $Destino "02_Base_Datos\")
  Push-Location $Destino
  try {
    Write-Host "-- restauracion: estado evolucionado + re-firma con llave nueva --"
    & $PyJuez "01_Motor_SSoT\tgd_generate_views.py" 2>&1 | Select-Object -Last 1
    & $PyJuez "01_Motor_SSoT\tgd_manifest.py" --publicar 2>&1 | Select-String -Pattern "GLOBAL_STATE_HASH|firma HMAC" | Select-Object -Last 2
    & $PyJuez "01_Motor_SSoT\tgd_validate.py" --json --sin-diario
    if ($LASTEXITCODE -ne 0) { throw "restauracion: validate no dio VERDE" }
    if (Test-Path "10_Frontend\start.mjs") { Write-Host "[V8] frontend incluido: node 10_Frontend/start.mjs --profile child  (UI 7432 / gateway 7434)" }
  } finally { Pop-Location }
  Write-Host "================================================================_RESTAURACION_V8_COMPLETA_"
  Write-Host "Llave: $LlaveTxt (movela fuera; canal separado)."
  exit 0
}

$LogInst = Join-Path (Get-Location) "log_instalacion_v8.txt"
Push-Location $Destino
try {
  Write-Host "-- activacion: fundacion -> ley -> prueba viva --"
  & $PyJuez "01_Motor_SSoT\tgd_activar_hijo.py" 2>&1 | Tee-Object -FilePath $LogInst
  if ($LASTEXITCODE -ne 0) { throw "activacion aborto (rc=$LASTEXITCODE); revisa $LogInst" }
  Write-Host "-- verificacion R1-R8 --"
  & $PyJuez "01_Motor_SSoT\tgd_refuerzos.py" --arranque | Select-Object -Last 3
  & $PyJuez "01_Motor_SSoT\tgd_microtest_f11.py" | Select-Object -Last 2
  if (Test-Path "10_Frontend\start.mjs") { Write-Host "[V8] frontend incluido: node 10_Frontend/start.mjs --profile child  (UI 7432 / gateway 7434)" }
} finally { Pop-Location }

Write-Host "================================================================_INSTALACION_V8_COMPLETA_"
Write-Host "Llave: $LlaveTxt (movela fuera; canal separado)."
Write-Host "Siguiente: cd $Destino; node 10_Frontend/start.mjs --profile child"
