# Auditoría forense · ruido, reproceso, cuello de botella y poda segura

Fecha: 2026-12-12 · Alcance: solo diagnóstico medido + registro por la puerta.
Cero podas ejecutadas en esta tanda: clasificar no es borrar. Trabajo previo
reutilizado: `BATOPT_DIAG.md` (E1/E2: coste de copia ya medido en diciembre),
`BATOPT_IMPL.md`, `ALGO_HIBRIDO_V62.md`, `PLAN_MEJORAS_V62.md`.

## 1. ¿Las 76.768 filas VERDE de `defect_log` son ruido? Criterio explícito

**Criterio de ruido adoptado** (declarado antes de medir): una fila de diario es
ruido informativo si su contenido (código, detalle, estado) ya apareció antes
sin transición de estado posterior — aporta únicamente la marca de que una
corrida ocurrió a esa hora. Si una fila estrena un detalle o cambia un estado,
aportó información nueva.

**Medido** (SQL sobre la BD viva, 78.334 filas):
- Solo existen **2 códigos**: `AUDIT_OK` (VERDE, 76.768) y `FORENSIC_AUDIT` (ROJO, 1.566).
- Detalles VERDE distintos: **4.142**; repeticiones sin novedad: **73.857 (94,28 %)**.
- **Transiciones de estado en toda la historia: 0.** Ningún detalle cambió de
  estado jamás; el detalle más repetido aparece **1.588 veces** idéntico.
- El diario no guarda GSH ni contexto de corrida: la fila repetida ni siquiera
  prueba *qué* estado confirmó, solo *cuándo*.

**Veredicto matizado**: como *información*, 94,28 % es ruido por el criterio
declarado. Como *prueba temporal de corridas*, conserva un valor residual
(forense de cuándo corrió el juez). Y como **ancla de manifiesto** tiene consumo
real: `tgd_checks_v2` verifica el conteo de `defect_log` contra el ancla
`hasta_id` del manifiesto (con aritmética de prefijo para corridas del juez).
**Podarlo sin reanclar rompe checks**; podarlo bien exige co-cambiar la
escritura (solo primer alta y transiciones), re-publicar manifiesto y probar
equivalencia de validate (mismos veredictos, anclas consistentes) + génesis
fresca 73/73. Viable, pero es slice de motor completo, no un borrado.

## 2. ¿Qué genera el reproceso? (medido)

Por cada slice gobernado en esta etapa, el sistema ejecuta como mínimo:
2× snapshot completo (rehearsal + batería con 120 `_copia()` potenciales),
3–4× validate (rehearsal solo, copias de batería, govern en vivo, FINAL),
2× regen (~22 s c/u medido), y por paquete: batería entera (1.546–1.785 s),
genesis de molde si cambió algo, manifiesto/vaciador/zip. La batería interna
re-copia el árbol por caso (ver §3): es el término dominante del reproceso,
seguido del validate completo repetido y el regen duplicado.

## 3. Cuello de botella: las copias del sandbox (hipótesis del Propietario)

**Confirmada en lo sustancial, matizada en el mecanismo.**
- BATOPT_DIAG (E2, dic-10): copytree del árbol (87 MB) mediana **4,915 s**;
  hardcopy con guardian mediana **1,477 s**; veredicto F09 idéntico en 2,24 s.
- Hoy: árbol de **2.213 ficheros / 94,7 MB**, BD de **50,1 MB** (53 % del árbol).
  `copytree` simple medido: **2,62 s**. `_copia()` real de la batería medida
  una vez: **8,85 s** (la varianza por contención/antivirus ya estaba medida en
  BATOPT_DIAG; una sola muestra no cierra cuál método gana hoy).
- Hay **120 llamadas** a `_copia()` en los ficheros de batería; las familias
  f15/f16 comparten snapshot por caché, el resto copia por caso.
  120 × ~5 s ≈ 600 s seriales de copia dentro de una batería de ~1.550 s:
  **las copias son el primer término del coste**, como sospechabas.
- La BD sola se copia en **0,04 s** (caché de página): el coste no son los
  bytes, son las **operaciones por fichero** (2.213 ficheros × enlaces/hash
  guardian/stat por caso). Por eso hardcopy ganó en dic-10 y por eso su
  ventaja hay que re-medirla, no darla por eterna.
- ¿Un proceso más rápido? Candidatos medidos o derivables, **ninguno aplicado
  en esta tanda**: (a) snapshot compartido por familia para todos los módulos
  de batería (protocolo ya probado en f15/f16: copia inmutable + guardian por
  stat; riesgo si un caso muta in-place sin copy-on-write); (b) copy-on-write
  del sistema de ficheros (no disponible medido en este Windows); (c) BD
  efímera por caso desde snapshot una sola vez + resto por enlaces duros
  (la BD en enlace duro se corrompe al mutar: exige copia real de la BD por
  caso mutante, 0,04 s — barato); (d) reducir el universo copiado (hoy viajan
  evidencias y vistas que la mayoría de casos no tocan; BATOPT ya recortó zips
  hermanos. Quedan ~94 MB donde el motor vivo son ~15 MB).

## 4. Hipótesis (34) — enunciado, evidencia, veredicto

| # | Hipótesis | Evidencia | Veredicto |
|---|---|---|---|
| H01 | El VERDE repetido sin transición es ruido informativo | 94,28 % sin novedad; 0 transiciones en 78.334 filas | **Confirmada** (criterio §1) |
| H02 | El VERDE repetido no aporta nada en absoluto | Aporta marca temporal de corrida (único valor residual) | **Parcial** |
| H03 | Podar el diario sin reanclar es seguro | `tgd_checks_v2` verifica conteos contra ancla `hasta_id` del manifiesto | **Refutada**: exige reanclaje conjunto |
| H04 | El diario es el cuello de botella en tiempo | Escritura total histórica trivial; validate completo 11 s incluye todo | **Refutada** |
| H05 | `_copia()` por caso domina la batería | 120 llamadas; ~5 s c/u ≈ 600 s de ~1.550 s; E2 previo | **Confirmada** |
| H06 | Los 50 MB de BD dominan la copia | Copia de BD sola: 0,04 s | **Refutada** (dominan nº de operaciones) |
| H07 | copytree simple ya gana a hardcopy | Hoy: 2,62 s vs 8,85 s (n=1 c/u); dic-10: inverso (1,48 vs 4,92) | **Parcial / no concluyente** (re-medir A/B) |
| H08 | El snapshot compartido ya mitiga | f15/f16 con caché; resto por caso | **Confirmada parcial** |
| H09 | Más paralelismo acelera la batería | BATOPT: contención de disco/antivirus infló ×4,7 | **Refutada** como palanca simple |
| H10 | validate completo por slice es imprescindible | `--solo`: 0,63–2,74 s vs 11,05 s completo; pero aserciones de conteo exigen completo (principio ya aplicado en batería) | **Parcial** |
| H11 | Regen ×2 por slice es duplicación | 22 s medido por regen; el 2º existe porque el hallazgo se registra entre medias | **Confirmada** (coste) / necesidad parcial |
| H12 | Molde+génesis por cambio frontend es ceremonia | Génesis cazó deriva real (REAL19/20 rojas → REAL21) | **Refutada** como ceremonia |
| H13 | Checks que nunca dispararon son prescindibles | `defect_log` no descompone por check (2 códigos) → uso **no demostrable** hoy | **No medida** (poda insegura) |
| H14 | Las filas INFO del proceso cuestan tiempo | Proceso entero: 1,34 s | **Refutada** |
| H15 | El escaneo de encoding es caro | Incluido en los 1,34 s del proceso | **Refutada** |
| H16 | dataset_health en el proceso es caro | Ídem | **Refutada** |
| H17 | Patrones sin éxito (80/92) no validan nada | El arbiter sí los usa contra cada op (PATTERN); `success_count` es otra telemetría | **Refutada** como poda |
| H18 | `checkpoint_artifacts` dormida cuesta | 0 filas; escritor solo al declarar artefactos (nunca ocurrió) | **Refutada** (coste cero) |
| H19 | Solape con prevalencia 0 es inútil | La guarda F6 rechazó conjuntos reales 2 veces en ensayos FRONT | **Refutada** |
| H20 | JEV es un cuello de latencia | 192 recibos históricos; validate no lo llama | **Refutada** |
| H21 | La caché de selección no se usa | `cache_access` = 21 accesos | **Confirmada** (uso bajo; coste ~0) |
| H22 | Los FINALes seriados son ceremonia | 39 paquetes; cada uno deja zip instalable + `paquete_listo` verificable | **Parcial** (valor/frecuencia) |
| H23 | El diario alimenta contadores visibles | snapshot cuenta `defect_log`; UI lo muestra | **Confirmada** |
| H24 | Las copias TEMP (2.148) ralentizan | Proceso total 1,34 s con inventario incluido | **Refutada** significativa |
| H25 | Los zips de raíz viajan en cada copia | Están fuera de `taller/` (no viajan en `_copia()` de hoy); en dic-10 sí pesaban (87 MB con zips) | **Refutada hoy** |
| H26 | El git-tree sucio (8.280) frena al motor | El motor no usa git; frena operaciones humanas | **Confirmada** (solo operativa) |
| H27 | El snapshot de rehearsal duplica el coste | 1 copia/slice (~3–9 s) frente a 120 de la batería | **Refutada** como cuello |
| H28 | La BD creciente frena el validate | 11,0 s hoy vs ~8–10 s históricos (BD menor) | **Parcial** (crecimiento lento) |
| H29 | Los contratos se reparsean siempre | F09 solo: 2,7 s con caché AST/hash-pyc | **Refutada** como mayor |
| H30 | check_54 completo es prescindible | Cazó el H9 de CANCEL en vivo esta semana (156 ficheros) | **Refutada** |
| H31 | La batería re-corre todo pese al rehearsal | Por diseño del paquete-aceptación; el rehearsal valida la spec, no el sistema | **Confirmada** (coste por contrato) |
| H32 | Las filas INFO sostienen gobernanza | Son recordatorios; ningún check depende de ellas | **Confirmada** (poda inocua pero ahorro ~0) |
| H33 | La evidencia histórica es podable | Dataset v8 entrena sobre findings/specs (2.415 specs en salud) | **Refutada** (degrada el dataset) |
| H34 | Los checks sin `--solo` son lentos por culpa del check | El coste es el arranque completo (11 s), no un check concreto (máx. solo 2,7 s) | **Refutada** |

## 5. Archivos innecesarios en la raíz (inventario medido)

Git: **8.280 entradas** (8.138 untracked): `estado/` 6.971 (evidencia viva de
trabajo, no SSoT), `herramientas_externas/` 1.050 (fotos), resto suelto.
En la raíz propiamente: **35 zips `TGD_Audit_Package*.zip` = 463,6 MB** (solo
`v6` FINAL39 es el vigente que cita `paquete_listo`), 2 backups de ~460–472 MB
(el `normal` es el referenciado por el comparador de Sesión; el `direct` no
tiene referencias localizadas en código), **98 `spec_*.json`** sueltos
(las specs aplicadas ya viven en `changeset_spec` de la BD), `_desc_b1.txt`,
`log_instalacion_v8.txt`, `ESTADO_PROGRESO.json`, carpetas `_descartes*`,
`evidencias/`, `llaves/`, `promo_hub/`, `registro/`, `scripts/`, `instalador/`
en raíz (espejo viejo conviviendo con `taller/instalador/`).

**Clasificación**: fuera de `taller/` no gobierna nada de esto; podarlo no
degrada calidad ni gobernanza *del sistema*, pero **esta auditoría no borra
nada**: cada candidato exige su verificación de referencias (grep en código y
BD) en su propio slice de limpieza del workspace, ya clasificado así en H35/H36
del trabajo de campo. Los únicos intocables: `TGD_Audit_Package_v6.zip`
vigente, `TGD_Backup_6d180731_normal.zip` (referenciado), `AGENTS.md`,
`README.md`, `ESTRUCTURA.md` y, por supuesto, todo `taller/`.

## 6. Poda segura: veredicto por candidato

| Candidato | Veredicto | Condición de seguridad |
|---|---|---|
| Diario VERDE (solo altas/transiciones) | **Viable con reanclaje** | Co-cambio escritura+manifiesto+check de prefijo; equivalencia de veredictos; génesis 73/73 |
| Raíz: zips viejos v7–v38 + EXCEPCION | **Viable** (fuera de gobernanza) | Verificar referencias (ninguna en código/BD); conservar v6 vigente |
| Raíz: `spec_*.json` sueltos | **Viable** (fuera de gobernanza) | Confirmar spec en `changeset_spec` por fichero |
| Raíz: backup `direct` | **No medida** | Comparar contenido/sha contra `normal` antes de decidir |
| Filas INFO del proceso | Inocua pero **sin valor** | Ahorro ~0; no merece el slice |
| Patrones sin éxito / checks sin rojo | **No podar** | Uso no demostrable ≠ inútil (H13/H17) |
| `checkpoint_artifacts` dormida | **No podar** | Coste cero; capacidad futura |
| Evidencia histórica / dataset | **No podar** | Degrada entrenamiento y auditoría (H33) |
| Optimizar `_copia()` (snapshot compartido total) | **Viable con prueba A/B** | Medir copytree vs hardcopy vs compartido (≥5 corridas c/u); equivalencia de veredictos por familia; negativa: caso mutante con snapshot compartido debe abortar o aislar |

## 7. Patrón derivado (registrado por la puerta)

Queda registrado **PAT-PROC-PODA-001** (forma_procedimiento, GOBERNANZA): la
poda segura como procedimiento con sus cuatro pasos obligatorios —
*telemetría uso/costo → equivalencia en copia → negativa que dispara si la
poda degrada → reversión probada* — y su prueba de batería. Ninguna poda
futura se ejecuta sin recorrerlo; podar sin él es exactamente la ceremonia
que esta auditoría vino a evitar.
