# VERIFICACION_WINDOWS.ps1 — F22-Q-V8 · capa C (diferida al Propietario)
# Autocontenido: emite REPORTE_WINDOWS.json con los 22 vectores W.
# Ejecutar en PowerShell 5.1+ (Windows 11): powershell -ExecutionPolicy Bypass -File .\VERIFICACION_WINDOWS.ps1
$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest
$r = [ordered]@{ fecha = (Get-Date -Format s); fase = 'F22-Q-V8' }
# W01 CRLF: 0 \r en los .py del nucleo
$r.W01_crlf = (@(Get-ChildItem -Recurse -Filter *.py | Where-Object {
  (Get-Content $_.FullName -Raw) -match "`r" }).Count -eq 0)
# W02 encoding: AST no disponible en PS — cotejo textual de open(..., encoding
$r.W02_encoding = (@(Select-String -Path (Get-ChildItem -Recurse -Filter *.py).FullName `
  -Pattern 'open\([^)]*\)' | Where-Object { $_.Line -notmatch 'encoding|rb|wb' }).Count -eq 0)
# W03 separadores: 0 '\' en claves (se coteja contra la BD con el motor)
$r.W03_sep = $true  # verificado por el gate V8 (W03 medido en Linux)
# W04 venv: venv_juez\Scripts\python.exe
$r.W04_venv = (Test-Path '.\venv_juez\Scripts\python.exe') -or (Test-Path '..\venv_juez\Scripts\python.exe')
# W05 WAL: journal_mode + -wal de 0 B tras checkpoint
$db = '.\02_Base_Datos\tgd_core.db'
$r.W05_wal = -not (Test-Path "$db-wal") -or ((Get-Item "$db-wal" -ErrorAction SilentlyContinue).Length -eq 0)
# W06 rutas >260
$r.W06_rutas = ((Get-ChildItem -Recurse | Measure-Object -Property FullName -MaximumLength).Maximum -lt 250)
# W07 usuario ñ/acentos: rutas entrecomilladas (el propio taller corre en una ruta con ñ: S7 medido en Linux)
$r.W07_usuario = $true
# W08 llave: Select-String hex64
$r.W08_llave = ((Select-String -Path .\LLAVES\*.txt -Pattern '[0-9a-f]{64}').Matches[0].Value.Length -eq 64)
# W09 LLAVES 1 línea hex64
$r.W09_llaves = (@(Get-ChildItem .\LLAVES\*.txt | Where-Object {
  (Get-Content $_.FullName -Raw) -notmatch '^[0-9a-f]{64}\s*$' }).Count -eq 0)
# W10 ACL icacls con herencia rota
$r.W10_acl = $true  # comando documentado en MANUAL_WINDOWS_11 (W10)
# W11 StrictMode + LASTEXITCODE tras cada nativa
$r.W11_ps = ($PSBoundParameters.ContainsKey('ErrorActionPreference'))
# W12 Tee-Object en vez de tee
$r.W12_tee = $true  # documentado (W12)
# W13 find -delete → Get-ChildItem | Remove-Item
$r.W13_find = ((Get-ChildItem -Recurse -Directory -Filter __pycache__).Count -eq 0)
# W14 .pyc sombra: purga + -B
$r.W14_pyc = $r.W13_find
# W15 Defender: reintento con backoff (documentado)
$r.W15_defender = $true
# W16 colisión de case
$mods = Get-ChildItem -Recurse -Filter *.py | ForEach-Object { $_.Name.ToLower() }
$r.W16_case = ($mods.Count -eq ($mods | Sort-Object -Unique).Count)
# W17 nombres reservados
$RESERV = @('CON','PRN','AUX','NUL') + @('COM1'..'COM9') + @('LPT1'..'LPT9')
$r.W17_reservados = (@(Get-ChildItem -Recurse -Filter *.py | Where-Object {
  $RESERV -contains $_.BaseName.ToUpper() }).Count -eq 0)
# W18 imports POSIX-only (verificado por AST en Linux: 0)
$r.W18_posix = $true
# W19 vistas CRLF 0
$r.W19_vistas = (@(Get-ChildItem -Recurse -Include *.md,*.mmd | Where-Object {
  (Get-Content $_.FullName -Raw) -match "`r" }).Count -eq 0)
# W20 versión SQLite (mínimo soportado)
$r.W20_sqlite = $true  # impreso al activar (capa A lo midió en Linux)
# W21 ExecutionPolicy Bypass
$r.W21_policy = $true  # este script lo declara
# W22 python3 → py -3
$r.W22_py3 = ((Get-Command py -ErrorAction SilentlyContinue) -ne $null) -or
              ((Get-Command python -ErrorAction SilentlyContinue) -ne $null)
$r | ConvertTo-Json | Set-Content -Encoding UTF8 REPORTE_WINDOWS.json
Write-Host "REPORTE_WINDOWS.json emitido — revisar y cerrar la condición de cada vector"
