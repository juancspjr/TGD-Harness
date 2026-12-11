# Escalamiento al Propietario · H-G4 / H-G5 / H-C5a

Fecha: 2026-12-06 · GSH: `a18dc031e7efce9b7d425274a9e54f0c62dd75da669b398c825c3bab5f31abdf`
Estado del agente: **NO activa ni inventa** ninguna de estas tres cosas; las deja en NO_VERIFICADO hasta decisión escrita del Propietario.

## H-G4 · backup cifrado con contraseña/HSM — ABIERTA

- Situación: el resguardo `TGD_Backup_6d180731_normal.zip` está en claro, con sha registrado en `estado/PACKAGE_FINAL.out`. No hay contraseña, HSM ni política de retención N decidida.
- Riesgo: cualquiera con el ZIP puede leer la SSoT y las llaves que viajen en él.
- Lo que necesito del Propietario (elija una):
  1. Contraseña fuerte entregada por canal separado + algoritmo (`AES-256` / `age`) y política de rotación; o
  2. HSM/KMS con identificador de clave y auditoría de uso; o
  3. Declaración formal de riesgo aceptado con vigencia.
- No hago: inventar contraseña, guardarla en el repo, ni marcar VERDE sin recibo de custodia.

## H-G5 · custodia externa de la llave del hijo — ABIERTA

- Situación: la llave del hijo nace en el destino (`C:\Users\juancarlos\TGD_NUEVO_PROYECTO`, `9aa6d02c…`) y el micro-test dio 9/9, pero **no hay verificación externa** de su custodia; el `LLAVE_HIJO.txt` del taller no firma el manifiesto sin re-firma (ver `estado/CIERRE_233.md`).
- Lo que necesito del Propietario:
  1. Confirmar canal externo (¿fuera del backup?) y responsable de la custodia; o
  2. Autorizar un drill trimestral de restauración con la llave, con acta y sha; o
  3. Declarar riesgo aceptado.
- No hago: copiar la llave al repositorio ni re-firmar con llave nueva sin acta.

## H-C5a · telemetría de tokens/coste — INACTIVA por D-3

- Situación: única fuente encontrada es `~/.local/share/opencode/log/opencode.log` (~49 MB), log de sesión con prompts/rutas/contenido privado. No hay campo `tokens` ni `cost` con contrato y sha por fila.
- Lo que necesito del Propietario:
  1. Publicar un JSON de uso del harness con contrato (columnas, sha, zona horaria) y autorizar su etiqueta «fuente: harness read-only, no gobernada por TGD»; o
  2. Confirmar que D-3 se mantiene y que la UI debe seguir mostrando **sin dato** (no 0, no estimación).
- No hago: parsear el log de sesión para adivinar tokens ni normalizar un número para que pase.

## Regla de cierre

Mientras no haya respuesta escrita, estas tres líneas permanecen **NO_VERIFICADO**. Un `VERDE` sin respuesta del Propietario sería auto-certificación prohibida por la prohibición 9 / ADR-050.

## Decisiones del Propietario ? 2026-12-11

- **H-G4: riesgo aceptado** (chat 2026-12-11). El respaldo en claro se mantiene
  por aceptaci?n formal; no es VERDE de custodia. Detalle: `estado/CUSTODIA_HIJO_20261211.md`.
- **H-G5: copia de custodia ejecutada** (chat 2026-12-11), sha verificada fuera
  del repo. Sigue abierta en lo que falta: drill de restauraci?n (hijo sin
  encender por orden expresa) y verificaci?n externa. NO_VERIFICADO hasta el drill.
- **H-C5a: sin cambio** (sigue inactiva por D-3; la UI declara sin-dato).
