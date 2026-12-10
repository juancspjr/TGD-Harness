# VISION_HOLISTICA · arquitectura y documentación derivada

Generado: `2026-11-27T03:36:33.662341+00:00`

## Capas

- SSoT SQLite con transacción atómica y guardas.
- Motor Python contratado por AST.
- Runner F0–F6 con TREN y presupuesto persistido.
- Vistas Markdown/MMD derivadas de la BD.
- Evidencia y registro encadenado.

## Vistas MMD vivas (11)

| Vista | SHA256 |
|---|---|
| `er_ssot.mmd` | `10359993b6795e971619ca4c8d02d9ae21b80ed1dcb415da57a53cf80cd8efed` |
| `flujo_puerta.mmd` | `56086f2bfd8e7ecfd6bb2e14654be7e29b5a85f2a376e266aa0de91e06782c0e` |
| `mapa_capacidades.mmd` | `2a9f7b4625f1846dda6421b2e6d085932efd8f3fafbf44e87c7c100e9f791891` |
| `mapa_deudas.mmd` | `0e142c284cf58e23a12e92902d816f3b5672d41704d576ca3d9a80399cb39f9b` |
| `mapa_patrones.mmd` | `47eff3859eaa634d638acd5700fbcfde139bc64fb4c506a948471ed75f79e521` |
| `nivel0.mmd` | `da28636b4c0aa36606d60577980c3a9ba4c129a921af8328ad3273a5f9625175` |
| `nivel1.mmd` | `d933d01686267c41c479b62051068ff1b9587d15ff426b534a1809628a4d818f` |
| `nivel2.mmd` | `03639c55f9ec6d630f26e9e059d2008f661a26a132bc3fc58476f059461e9ce6` |
| `nivel3.mmd` | `874ad4e76f7d977bd1876120929f2c0faf47a263bbf5753ed69b860a35ca5cd8` |
| `nivel4_gobernanza.mmd` | `e053ad849d124d22bb1653197fada12b64b969e4966b8e601708d2bd96e81beb` |
| `nivel5_linaje.mmd` | `b338b9ca9d23ffe7b178c57617fa0cb9f8b5c718d7ab4a741c9d80bd4243b793` |

## Regla de documentación

Un documento operativo solo es ACTUAL si contiene el GSH vivo. El resto se declara HISTORICO o STALE; nunca se editan cifras a mano.

## Comandos ejecutables

```powershell
python -B 01_Motor_SSoT/tgd_generate_views.py
python -B 01_Motor_SSoT/tgd_contract_scan.py --verificar
python -B 01_Motor_SSoT/tgd_manifest.py --publicar
```
