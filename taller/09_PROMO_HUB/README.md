# PROMO-HUB · app de dominio (Node 24, sin dependencias)

Landing de ejemplo para el dominio `promo_hub`: gate +18, secciones separadas
TikTok/Instagram, sección After, media con titularidad/consentimiento, comentarios
moderados y export CSV para el motor TGD.

## Arranque

```bash
cd taller/09_PROMO_HUB
node app/db.mjs        # crea promo_hub/data/hub.db (fuera del taller)
node app/export.mjs    # escribe promo_hub/export/*.csv (fuera del taller)
node app/server.mjs    # http://127.0.0.1:8099
```

La BD vive en `promo_hub/data/hub.db` (workspace), no en el taller: ejecutar la app
no muta el manifiesto firmado. Las imágenes de la modelo **no** se versionan ni se
publican; la UI usa placeholders CSS y el admin sustituye la media con consentimiento.

## API

- `GET /api/state` — secciones/enlaces/media/comentarios aprobados. Sin cabecera
  `x-adult-confirmed: 1` excluye la sección y los enlaces `+18`. Con `?share=1` la
  vista compartible no envía la cabecera.
- `POST /api/comments` — `{seccion_id, texto}` → nace `pendiente`, `moderador=NULL`.
- `POST /api/admin/comment` — cabecera `x-admin-token`; `{id, estado}` aprobado/rechazado;
  al aprobar fija `moderador='P1'`.
- `POST /api/admin/media` — cabecera `x-admin-token`; exige titularidad, consentimiento,
  alt y licencia si `publicada=1`; registra una `sustitucion` con `P1`.
- `GET /api/export` — cabecera admin; regenera `export/*.csv`.

Token de demo: `PROMO_ADMIN_TOKEN` (por defecto `demo-admin`). En producción se define
por variable de entorno; nunca en la URL.

## Export CSV

`app/export.mjs` genera una tabla por archivo con el mismo esquema que
`07_Mecanismos_Dominio/descriptor_promo_hub.json`:

`sitio`, `secciones`, `enlaces`, `media`, `comentarios`, `perfiles`, `efectos`,
`metricas`, `sustituciones`.

El descriptor `descriptor_promo_hub_csv.json` lee la copia congelada del export real
en `04_Evidencia_Correcciones/DOMINIO_PROMO_HUB_APP_223/export/` y vuelve a ejecutar
las **28 reglas EVAL3** sobre el export de la app. La app escribe su export vivo en
`promo_hub/export/` (fuera del taller) para no mutar el manifiesto firmado.

## Las 28 reglas

El fixture de la app cumple las 28 reglas del descriptor: +18, enlaces adultos fuera
de la vista pública, TikTok/Instagram separados, https/sin token, secciones contiguas
y no vacías, media con titularidad/consentimiento/alt/licencia, comentarios aprobados
solo con moderador, admin con edad, fallbacks, LCP/INP/CLS y sustituciones con admin.

## Límite declarado

Es una app de **dominio** para demostrar la absorción y el export; no es un CMS
completo. La administración real de imágenes y la moderación se ejercen por API con
token. La entrega externa del dominio se registra por la puerta TGD con su recibo.
