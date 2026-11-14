# ESTRUCTURA del workspace TGD

| Carpeta | Rol | ¿Quién escribe? |
|---|---|---|
| taller\ | PROYECTO gobernado (54 checks, 3 anclas) | SOLO por la puerta |
| custodia\ | zips durables + punto de retorno | el cierre |
| estado\ | mediciones (catálogo, progreso, cobertura) | diagnósticos read-only |
| evidencias\ | pruebas de sesión, fuera del perímetro anclado | el cierre |
| sandbox\ | copias desechables | cualquiera; se borra |
| llaves\ | hex64 de rescate | NUNCA dentro de un zip |
| instalador\ | cómo nace un taller nuevo | versionado |
| herramientas_externas\ | prototipos read-only | libres hasta madurar |
| _descartes\ | retirado con motivo | libre |

REGLA ÚNICA: leer es libre en todas partes.
Escribir DENTRO de taller\ solo por tgd_preflight → tgd_amend.