# EVASION · vectores y límites del sandbox

Generado: `2026-11-27T03:36:33.662341+00:00`

## Modelo de amenaza

El sandbox² es una COPIA DETERMINISTA. No impone aislamiento de red, secretos, rutas o permisos. Esa garantía permanece NO_VERIFICADA.

## Vectores cubiertos

- SQL directo sin sesión.
- Token TX_OWNER falsificado.
- Manifiesto mutado.
- Arista usa sobrante.
- Score de faro con validate rojo.
- Recibo de entrega autocertificado.

## Regla

Toda negativa debe enrojecer en copia y dejar el vivo intacto. Un test que no puede fallar es métrica, no garantía.

## Comandos ejecutables

```powershell
python -B ../herramientas_externas/proof_garantias_1165.py
python -B ../herramientas_externas/proof_faro_hardgate_1160.py
```
