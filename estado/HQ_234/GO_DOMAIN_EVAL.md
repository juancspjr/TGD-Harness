# Evaluación · ¿Y si el dominio fuera Go? (componente extractor)

Fecha: 2026-12-11 · Prototipo: `estado/BATOPT_EXP/go_extractor_proto.py` ·
Sandbox: `estado/BATOPT_EXP/sandbox_go.py` (log `SANDBOX_GO.log`).
**Nada aplicado al motor**: evaluación medida, como la de Rust
(`RUST_DOMAIN_EVAL.md`, cuyo extractor SÍ se gobernó en #2157/#2158).

## Hoy, para un dominio Go (medido)

- Contratos `.go` en la BD: **0** (igual que Rust antes de #2157).
  La capacidad C13 «multi-lenguaje» declara la ventana «0 TS/Rust» y
  extractores de código como pieza faltante; Go entra en el mismo hueco.
- No hay toolchain Go en esta máquina (`go` no reconocido): la
  verificación por compilación queda **NO_MEDIDA**; el corpus real usado
  son los fixtures de `rust-anything` (código Go real de prueba).

## Prototipo medido (stdlib puro)

Extractor por archivo `.go`: blanquea comentarios/literals (incluidos
raw strings con backticks) preservando posiciones; items a profundidad 0
(`func` con nombre, métodos `(Receiver).Name`, `type Name …`,
`const/var` sueltos y en bloque); imports simples y en grupo con
alias/`_`/`‘’`, clasificados std (`fmt`, `strings`…) vs internos
(prefijo del módulo en `go.mod`) vs externos; hash de superficie
`kind:nombre@paquete` ordenado, estable ante comentarios.

| Prueba | Resultado |
|---|---|
| Módulo sintético (verdad por construcción, 3 archivos) | **9/9 items exactos**, imports clasificados 4/4 (std/interno) |
| Fixtures reales (`rust-anything/tests/fixtures/go`) vs regex independiente | **16 en intersección** (proto 17 nombres, grep 20); diferencias explicadas: `(Point).Norm` vs `Norm` (misma firma, distinta convención de nombre) y 3 falsos positivos del grep (`b`, `d`, `out` locales) |
| Compilación del sintético | **NO_MEDIDO** (sin toolchain Go en esta máquina) |

## Go vs Rust como dominio (para decidir el orden)

- **A favor de Go**: sin macros; imports explícitos por archivo; paquetes
  por directorio (el módulo de un item es mecánico); profundidad 0 separa
  declaraciones de cuerpos sin ambigüedad de lifetimes. El extractor es
  más simple y su error típico es menor que en Rust.
- **Limitaciones Go**: build tags (se recorren todos = sobre-aproxima,
  lado seguro); cgo opaco; genéricos (se cuenta el nombre base del
  receiver); funciones anónimas asignadas no son items con nombre.
- **Rust** ya tiene extractor gobernado en canary (#2157/#2158); el ancla
  de contratos por perfil está diseñada para ambos lenguajes.

## Componente propuesto (cuando se autorice)

`CAP:EXTRACTOR_GO_STDLIB` con el mismo molde que Rust (slice de extractor
+ capacidad en probación + caso de batería con crate sintética temporal),
y el **ancla de contratos por perfil de dominio** como slice común
Rust+Go (F09 por perfil: `.rs`/`.go` del dominio con hash de superficie,
aristas derivadas a OBS-2/Atlas/`tgd_deps` sin tocar su código).

## Veredicto

**Viable y más simple que Rust en lo estructural**; prototipo exacto en
sintético y acuerdo alto en real, con el caveat honesto de la compilación
no medida por ausencia de toolchain. No se aplica nada sin autorización;
instalar Go (o gobernar el extractor con el corpus de fixtures) es el
primer paso si se aprueba.
