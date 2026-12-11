# Custodia de llave del hijo ? 2026-12-11 (H-G5)

Orden del Propietario (chat 2026-12-11): ?has una copia de custodia al hijo? y
?el hijo aun no lo enciendas?. **El hijo NO fue arrancado** en esta operaci?n.

- Origen: `C:\Users\juancarlos\TGD_NUEVO_PROYECTO\LLAVE_HIJO.txt`
- Copia de custodia: `C:\Users\juancarlos\TGD_CUSTODIA\hijo_TGD_NUEVO_PROYECTO_20261211\LLAVE_HIJO.txt`
  (fuera del repositorio TGD y fuera del backup del hijo; no se versiona en git)
- sha256 del archivo (copia == origen, verificado byte a byte): `da48866ddce26753d3984bb873487132a0fbda8702f5d9d98fe9e29bdeda9256`
- El contenido de la llave NO se imprime ni se registra en el repo.
- `llave_id` en `estado/HIJO_NUEVO/hijo.json` (`9aa6d02c?`) usa otra derivaci?n; no es el sha256 del archivo y aqu? no se afirma equivalencia.

Estado H-G5 tras la copia: **mitigada, NO cerrada**. Falta el drill de restauraci?n
con la llave (no ejecutado: el hijo no se enciende por orden expresa) y la
verificaci?n externa. Sigue NO_VERIFICADO hasta el drill.

## H-G4 ? riesgo aceptado por el Propietario (2026-12-11)

Orden del Propietario (chat 2026-12-11): ?acepto el riesgo?. Queda registrado:
el respaldo `TGD_Backup_6d180731_normal.zip` permanece **en claro, sin "
"contrase?a/HSM**, por aceptaci?n formal del riesgo. Esto NO es un VERDE de "
"custodia: es la declaraci?n de riesgo aceptado (opci?n 3 del escalamiento), "
"con vigencia hasta nueva orden. El agente no invent? contrase?a alguna.
