# TGD · instala el arranque automático del frontend para el usuario actual.
# Crea un acceso directo en Startup que ejecuta ABRIR.cmd (ventana minimizada).
# Para quitarlo: borra "TGD Frontend.lnk" de la carpeta Startup.
$ErrorActionPreference = "Stop"
$frontend = Split-Path -Parent $PSScriptRoot
$target = Join-Path $frontend "ABRIR.cmd"
if (-not (Test-Path $target)) { Write-Host "ERROR: falta ABRIR.cmd"; exit 2 }
$startup = [Environment]::GetFolderPath("Startup")
$lnk = Join-Path $startup "TGD Frontend.lnk"
$wsh = New-Object -ComObject WScript.Shell
$sc = $wsh.CreateShortcut($lnk)
$sc.TargetPath = $target
$sc.WorkingDirectory = $frontend
$sc.WindowStyle = 7
$sc.Description = "TGD · superficie local gobernada (7431/7433)"
$sc.Save()
Write-Host "Acceso creado: $lnk"
Write-Host "Se abrirá en el próximo inicio de sesión; para probar ahora: $target"
