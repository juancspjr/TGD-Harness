# Evaluación · ¿Y si el dominio fuera Rust? (componente extractor)

Fecha: 2026-12-11 · Prototipo: `estado/BATOPT_EXP/rust_extractor_proto.py` ·
Sandbox: `estado/BATOPT_EXP/sandbox_rust.py` (log `SANDBOX_RUST.log`).
**Nada aplicado al motor**: esto es evaluación con prototipo medido, para decidir.

## Qué tenemos hoy para un dominio no-Python (medido)

- La capacidad **C13 «multi-lenguaje»** ya declara el hueco: extractores
  `CAP:EXTRACTOR_CSV/JSON/MARKDOWN_STDLIB` en **probación** (canary
  json/md/csv 251/251 + 3 negativas, sin activación) y ventana
  «44 contratos Python; **0 TS/Rust**»; motivo: «falta activación por la
  puerta y extractores de lenguajes de código» (`CAPACIDAD_C13_97.json`).
- Contratos `.rs` en la BD: **0**. F09 (caja negra) solo contrata Python.
  Un hijo con dominio Rust dejaría su código de dominio **fuera de los
  contratos AST**: sin hash de superficie, sin aristas derivadas, y por
  tanto sin OBS-2 ni Atlas para ese código. La gobernanza lo cubriría
  solo por las vías agnósticas (snapshots, tareas, preflight de specs).
- La migración total del motor a Rust sigue **NO-GO** (evaluación previa:
  ningún parser Rust es CPython-AST-idéntico; los contratos Python SON el
  objeto gobernado). La pregunta correcta no es «motor en Rust» sino
  «extractor de dominio Rust» dentro del motor Python actual.

## Prototipo medido (stdlib puro, sin dependencias nuevas)

Extractor estructural por archivo `.rs`: blanquea comentarios/literals
preservando posiciones, encuentra items
(`fn/struct/enum/trait/type/union/const/static/impl/macro_rules/mod`)
con su módulo contenedor (incluidos `mod` inline por brace-matching),
aristas `use` (con expansión `a::{b, c as d}`) y `mod` declarados, y un
**hash de superficie** = sha256 de líneas `kind:nombre@modulo` ordenadas.

Resultados (`sandbox_rust.py`):

| Prueba | Resultado |
|---|---|
| Crate sintética (3 archivos, verdad por construcción) | **13/13 items exactos**, 4/4 `use` esperados, 0 falsos |
| La crate sintética compila (`cargo check --offline`) | rc=0 |
| Hash ante comentarios/espacios nuevos | **estable** (no se mueve) |
| Hash al renombrar `fn run` → `fn sprint` | **cambia** (detecta drift de superficie) |
| Archivo real `itoa-1.0.19/src/lib.rs` vs regex independiente | **15/15 nombres coinciden**, 0 diferencias en ambos sentidos; 51 items (con impls/macros), 14 `use` |

Limitaciones declaradas del prototipo (heredables al componente):
cuerpos de macros opacos; ramas `#[cfg]` se recorren ambas (sobre-aproxima
aristas: lado seguro para gobernanza); sin expansión de proc-macros;
la superficie v1 no caza cambios de *cuerpo* sin cambio de firma
(un v2 puede hashear rangos por item con brace-matching).

## Componente propuesto (cuando el Propietario lo autorice)

`CAP:EXTRACTOR_RUST_STDLIB` siguiendo el patrón canary existente
(CONTRACT_SCHEMA v1, negativos que disparan), en slices por la puerta:

1. **Extractor en el motor** (`tgd_rust_extract.py`, stdlib): items +
   aristas `use/mod` + hash de superficie por archivo, con su contrato.
2. **Capacidad y criterios**: declarar la capacidad (capa proceso) con
   criterio ejecutable y negativa (p. ej. renombrar una `fn` pública sin
   re-anclar → contrato en ROJO, patrón F09).
3. **Ancla de contratos `.rs` por perfil de dominio**: el check de
   contratos del hijo contrata `.rs` del dominio con el hash de
   superficie (opt-in por perfil, como los checks NO_APLICA de dominio);
   las aristas derivadas alimentan H06/OBS-2 y el Atlas/`tgd_deps`
   sin tocar su código (el grafo ya es agnóstico al lenguaje).
4. **Casos de batería**: drift de superficie plantado → ROJO; `use` a
   módulo no declarado → extremo no declarado cazado.

Beneficio directo para el uso del Atlas con agentes: un nodo Rust
aparece con sus superiores/inferiores igual que uno Python, y
`tgd_deps.py` lo responde en 0,2s sin saber de Rust.

## Veredicto

**Viable y acotado**: el extractor stdlib medido acierta exacto en
sintético y 15/15 en real; el trabajo restante es gobernanza (capacidad,
criterios, ancla por perfil, negativas), no investigación de parseo.
No se aplica nada sin autorización expresa del Propietario.
