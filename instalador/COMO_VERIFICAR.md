# COMO_VERIFICAR — F22-Q-V8.4 entrega organizada (3 zips)

## Qué debe dar

| Qué | Valor esperado |
|---|---|
| GSH | `9cac859b4833969e555a052d5ccdd021663ed5c8337e23024e85bafeed28fac3` |
| Eslabones | **509** |
| Contratos | **44** |
| Criterios | **202** |
| Checks | **54** |
| Veredicto | **VERDE 54/54** |

## Pasos

1. Descomprime `1_TALLER_V8_4.zip` en una carpeta nueva (p. ej. `taller_v84`).
2. Copia `3_INSTALADOR_WINDOWS/LLAVES/` junto al taller o exporta la variable como abajo.
3. En PowerShell nativo (sin grep, sin =\K):

```powershell
cd taller_v84
$env:TGD_CLAVE_RAIZ = (Select-String -Path ..\3_INSTALADOR_WINDOWS\LLAVES\LLAVE_PADRE.txt -Pattern '[0-9a-f]{64}').Matches[0].Value
python -B 01_Motor_SSoT\tgd_validate.py
```

4. La última línea debe decir `VEREDICTO: VERDE — 54/54 verificaciones conformes` y la línea
   `GLOBAL_STATE_HASH: 9cac859b…` debe coincidir con la tabla. Eslabones/contratos/criterios
   se imprimen en el cuerpo del validate (509 eslabones · 44 contratos · criterios 202).
5. Los 22 vectores W: `powershell -ExecutionPolicy Bypass -File .\VERIFICACION_WINDOWS.ps1`
   (emite REPORTE_WINDOWS.json).
6. Verificar los zips: `Get-FileHash <zip> -Algorithm SHA256` y comparar con MANIFIESTO_ENTREGA.json.

## Nota sobre la llave
`LLAVE_PADRE.txt` es UNA línea hex64. El identificador va aparte en `LLAVE_PADRE_ID.txt`:
`LLAVE DEL PADRE · TGD V8 · commit 7ab37c0`.
