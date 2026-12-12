# Auditoría del frontend por módulo · 2026-12-12 (en vivo, navegador real)

Método: pila activada (7431/7433), navegación real por vista en el navegador
in-app: errores de consola, fallos HTTP de red, esqueletos residuales,
denominadores visibles contra conteos de BD, y lectura del código de cada
vista/gateway. Cero errores de consola y cero respuestas ≥400 en las 8 vistas.

## Por módulo

| Vista | Estado medido | Hallazgo |
|---|---|---|
| 01 Atlas | Funciona | Grafo vivo (2557 cambios, GSH actual). El tour de bienvenida cubre la vista en la primera visita (descartable). Capa «decisiones 585» ≠ tabla decisions (596: 588 accepted + 8 superseded): el grafo deriva nodos, no cuenta la tabla — denominador distinto sin declarar en la vista. |
| 02 Flujo | Funciona | 115 flujos · 41 procesos · 2557 cambios · 153 abortos. Sin errores. |
| 03 Intake | Funciona | Determinista, sin LLM, no escribe: convierte a propuesta con sha. |
| 04 Registro | Funciona (nuevo) | Patrones: 99 filas = 92 BD + 7 grupos; vault 37 = 30 + 7. Censo real «92 en BD · 30 en vault · 572 propuestas · 1085 éxitos». La sección tarda: el primer pintado se ve vacío unos segundos. |
| 05 Auditoría | Funciona (nuevo) | «80 reconstruibles visibles · 2858 en BD» con denominador. 13 métricas con check. |
| 06 Harness | Funciona | Probes CLI reales (exit + comando). |
| 07 Sesión | Funciona con ventana corta | Contador honesto: «60 visibles · 600 en ventana · 2857 construidos · histórico BD 9758». **Faltante real:** al agotar la ventana de 600, «cargar más» no puede seguir (paginar sobre lo mismo) — el histórico construido (2857) queda fuera sin mecanismo. Texto fijo del comparador de backup con nombre/sha hardcodeados en la vista (hoy coinciden con el endpoint, pero rotarán y mentirán). |
| 08 Motor | Funciona lento | Cobertura completa (97 módulos, 73 checks, 319 criterios por clase) pero el primer pintado tarda varios segundos en «consultando…» sin aviso de tardanza. |

## Transversal (la causa raíz de «no se actualiza»)

1. **Sin refresco automático fuera de Sesión**: el snapshot se carga una vez
   por scope; Atlas/Flujo/Registro/Auditoría/Motor quedan congelados hasta
   navegar o recargar, aunque la puerta siga aplicando cambios. Sesión sí
   hace polling propio; el resto no.
2. **Sin acciones de mantenimiento**: regenerar vistas, validar, cotejar,
   limpiar copias o empaquetar exigía pedirlo por chat. No había ningún
   botón que ejecutara los scripts gobernados.
3. **Cargas lentas sin timeout visible**: cobertura (subproceso Python) y
   patrones tardan; la vista parece rota unos segundos.

## Mecanismos a implementar (esta tanda, por la puerta)

- **S-ACTUALIZACION**: refresco suave global cada 30 s (salta si hay drawer
  abierto, foco en un campo, pestaña oculta o vista Sesión, que ya hace
  polling); indicador de frescura en la chrome. En Sesión, «cargar más»
  amplía la ventana a 8000 construidos cuando agota la de 600. Texto del
  backup derivado del endpoint, sin nombre/sha fijos.
- **S-ACCIONES**: panel «Mantenimiento por script» en la Vista Motor con
  whitelist del gateway (sin SQL, sin input del usuario en el comando):
  validar (`tgd_validate --sin-diario`), proceso/cotejo (`tgd_proceso`),
  limpiar copias (`--limpiar-copias`), regenerar vistas (`regen.py` si
  existe en este workspace; en un hijo sin ese script: 501 honesto) y
  paquete completo como **job asíncrono** con estado consultable
  (`tgd_package.py`, ~25 min; un solo job a la vez).

## Declarado, no tapado

- Denominador del Atlas (nodos derivados) vs tabla: se declara en el
  informe; corregirlo exige tocar la derivación del grafo (slice propio).
- Latencia de cobertura: es el cálculo real del motor; el panel de
  acciones permite correrlo bajo demanda con resultado visible.
