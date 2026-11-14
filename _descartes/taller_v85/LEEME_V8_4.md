# LEEME · Taller TGD V8.4

> GSH `9cac859b4833969e555a052d5ccdd021663ed5c8337e23024e85bafeed28fac3` ·
> 509 eslabones (433 aplicados) · 202 criterios · 44 contratos · 54 checks.
> VERDE 54/54 ×2 medido. Custodia por identidad:
> `upload/TGD_CUSTODIA/9cac859b_509_91715aff.zip`.

## Qué es esto

El durable del taller TGD al cierre de la fase F22-Q-V8.4 (ronda r1
de custodia + r2 de tarjeta). La fuente de verdad es la BD
(`02_Base_Datos/tgd_core.db`), el motor (`01_Motor_SSoT/`) y el
MANIFEST ancla. Esta ronda (r2) partió AGENTS.md en 3 bloques
(invariante / derivado / dominio, ADR-072) con 4 checks nuevos y la
9ª prohibición: entrega = subida con botón visible + sha256 confirmado.

## Restaurar

```
unzip 9cac859b_509_91715aff.zip -d taller && cd taller
export TGD_CLAVE_RAIZ=<hex64 de upload/CLAVE_RAIZ_TGD.txt>
python3 -B 01_Motor_SSoT/tgd_validate.py   # VERDE 54/54
```

## Verificar el paquete

```
sha256sum 9cac859b_509_91715aff.zip   # 91715affb89b305d…7001
python3 -B 06_Herramientas_Auditor/tgd_agents_card.py --check stale
```

La identidad se restaura por GSH+eslabones+sha256 medidos, nunca por
el nombre del archivo (V3/V4 pagaron esa lección).
