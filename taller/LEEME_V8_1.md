# F22-Q-V8.1 · LEEME de continuidad (regla anti-reciclaje)

## Qué es este paquete
Estado FINAL del taller TGD tras la fase de fundación V8.1:
- **GSH**: f9a797f596f17a3b3f72b69f1fe5f830f8938ebba308a2e84b0bdb11db82bd68
- **validate**: VERDE 53/53 ×2 (determinista) · 466 eslabones · 44 contratos · 187 criterios
- **Novedad de la fase**: ADR-068 (frontera identidad/acceso canon/disco) · ADR-069 (check 54
  ANTI-HARDCODEO por AST, 12 clases medidas) · ADR-070 (VISTA_PROGRESO) ·
  `01_Motor_SSoT/tgd_view_progreso.py` (viaja DENTRO del motor con contrato anclado #457) ·
  10 criterios nuevos exigibles · changesets #457-#466 · 9 tareas V8.1 (6 completadas, 3
  pendientes: F2 rutas, F3 check 54, F5 publicación-final con Windows).

## Cómo continuar la próxima sesión (sandbox reciclado — no perder el progreso)
1. Descomprimir este zip: `unzip PAQUETE_COMPLETO_V8_1.zip -d /tmp/v81/work/`
2. `export TGD_CLAVE_RAIZ=$(grep -oE '[0-9a-f]{64}' LLAVES/LLAVE_PADRE.txt | head -1)`
3. `cd motor_v8_1 && python3 01_Motor_SSoT/tgd_validate.py` → VERDE 53/53 · GSH == f9a797f5…
4. **PASO OBLIGATORIO ANTES DE CERRAR CUALQUIER SESIÓN**: correr la vista de progreso y
   guardar el snapshot:
   `python3 01_Motor_SSoT/tgd_view_progreso.py --json ESTADO_PROGRESO_<fase>.json`
   (la vista re-deriva trayectoria/cobertura/ruido/automatización del diario — cualquiera
   puede recomputarla; es observación, no estado: el GSH firmado manda).
5. Pendientes de la fase: T-V81-007 (F2: resolver HIJO-VERIFIED por env→__file__→
   NO_VERIFICADO sin dummy), T-V81-008 (F3: check 54 como módulo del motor con 12
   negativas armadas), T-V81-006 (F5: prueba cruzada Windows 11 del Propietario).

## Reglas de hierro de la sesión
- Medir antes de escribir · toda métrica con ventana · nada se amnistía: los abortos del
  gate se leen como spec y se reparan por la puerta (preflight → amend).
- Identidad ≠ acceso: canon() para la BD (POSIX), disco() para el filesystem.
- Jamás fabricar el artefacto que un check busca (EVIDENCIA-FABRICADA = ROJO).
