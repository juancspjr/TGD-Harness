# F22-Q-V8.2 · LEEME de continuidad (regla anti-reciclaje de sesión)

## Qué es este paquete (TODO el árbol — corrección del hallazgo H-H)
motor_v8_2 (estado final vivo) · motor_v8_2_congelado (copia sellada del mismo
estado) · padre_v8_datos · padre_t14_congelado · hijo_generado · instalador
(00_BASE_SEMILLA) · LLAVES · DOCUMENTACION · EVIDENCIAS · INFORME_V8_2.pdf ·
ESTADO_PROGRESO_V8_2.json · SHA256SUMS_V8_2.txt · este LEEME.

- **GSH final**: 636bb199c250733d39168f6e80d2ccbfc585fb4e68f73af6fbc720026abe71ed
- **validate**: VERDE 54/54 ×2 (con TGD_HIJO_ESTADO exportado; sin él solo
  HIJO-VERIFIED queda NO_VERIFICADO — correcto por diseño: jamás una ruta
  absoluta de la máquina de desarrollo, jamás fabricar el archivo).
- **V8.2 implementó la ley** (V8.1 pagó las enmiendas): canon()/disco()
  (0 claves con backslash en contracts/views/dependencies) · H1 resuelto ·
  check 54 ANTI-HARDCODEO por AST (12 clases, 12/12 negativas armadas) ·
  H6 (6 opens con encoding utf-8) · {umbral} formateado · veredicto=resultado
  por defecto (causa raíz H-G) · observador reubicado a 06_Herramientas_Auditor
  (motor vuelve a 44 contratos) · 3 correcciones de medición (tasa_rojo_diario,
  ruido real, enum de deudas).

## Cómo continuar la próxima sesión (sandbox reciclado)
1. `unzip PAQUETE_COMPLETO_V8_2.zip -d /tmp/v83/work/`
2. `export TGD_CLAVE_RAIZ=$(cat LLAVES/LLAVE_PADRE.txt | grep -oE '[0-9a-f]{64}' | head -1)`
3. `export TGD_HIJO_ESTADO=<ruta de tu hijo_estado.json en TU disco>` (solo para
   HIJO-VERIFIED; sin él, ese único check queda NO_VERIFICADO y el resto corre)
4. `cd motor_v8_2 && python3 01_Motor_SSoT/tgd_validate.py` → VERDE 54/54 ·
   GSH 636bb199…
5. **PASO OBLIGATORIO ANTES DE CERRAR CADA SESIÓN**:
   `python3 06_Herramientas_Auditor/tgd_view_progreso.py --json ../ESTADO_PROGRESO_<fase>.json`
   (la vista ya corre desde las herramientas de auditoría y usa la ventana del
   gate; el snapshot viaja en cada paquete).

## Pendientes declarados (sin amnistía)
- CRIT-068-2: la prueba cruzada Linux/Windows 11/macOS real — corre el protocolo
  de la Tabla 2 del INFORME_V8_2.pdf en tu Windows y compara GSH.
- Hash AST entre Python 3.11/3.13/3.15 (solo 3.12 aquí).
- Los 12 anti-patrones a system_patterns por pattern_upsert (specs dedicadas).
- 88 avisos H7/H8/H10 (deuda con id: DEUDA-V82-AVISOS-H7).
