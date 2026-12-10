# WINDOWS_11 · operación exacta en Windows

Generado: `2026-11-27T03:36:33.662341+00:00`

## Requisitos

Python 3 y PowerShell. La raíz se deriva de la sesión; no se escriben rutas absolutas de máquina.

## Validación

```powershell
$env:TGD_RAIZ=(Resolve-Path .)
python -B 01_Motor_SSoT/tgd_validate.py --json --sin-diario
python -B 01_Motor_SSoT/tgd_manifest.py --verificar
python -B 01_Motor_SSoT/tgd_package.py --solo-pruebas
Remove-Item Env:TGD_RAIZ
```

## Cierre

El cierre exige validate VERDE ×2, proofs existentes con SHA, checkpoint sin falsas y registro encadenado.
