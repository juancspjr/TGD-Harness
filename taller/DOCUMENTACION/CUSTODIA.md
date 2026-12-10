# CUSTODIA · recuperación y limpieza segura

Generado: `2026-11-27T03:36:33.662341+00:00`

## Principios

- La base y el manifiesto son la fuente de verdad.
- La restauración se hace con el instrumento canónico, nunca reescribiendo historia.
- La limpieza conserva todo archivo citado y archiva lo único antes de borrar.
- Toda operación de borrado exige confirmación explícita y deja recibo.

## Procedimiento

1. Medir el estado con `od_estado.py --dry-run`.
2. Inventariar referencias de sandbox.
3. Archivar únicos con manifiesto SHA.
4. Aplicar limpieza confirmada.
5. Validar dos veces y comprobar GSH estable.

## Comandos ejecutables

```powershell
python -B ../herramientas_externas/tgd_restore_verde.py --help
python -B ../herramientas_externas/tgd_sandbox_cleanup.py --ultimos 3
```
