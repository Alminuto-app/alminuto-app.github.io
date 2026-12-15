# Al Minuto

Noticias, opinión y partidos en hora de España. Web: https://alminuto-app.github.io/

- `index.html`: copia EXACTA de la página de la app de Claude (artifact 4778163b-bf68-4f7e-a6f0-ef0945117016)
  con un único bloque añadido en `<head>` entre `<!-- WEB: ... -->` y `<!-- /WEB -->` (icono, manifest y `am-shim.js`).
- `am-shim.js`: hace de `claude.use("db")` leyendo `data.json`, así la página funciona sin cambios.
- `data.json`: `{"<colección>": {"<id>": {...}}}`, igual que la base de datos de la app. Lo actualizan las
  tareas programadas con `python3 tools/apply.py ops.json` (mismas ops que `db_write`).
- `_blob/<opaque_id>`: imágenes (fotos de Wikimedia Commons, escudos), en la misma ruta `/_blob/<id>` que usa la app.

## Copiar un nuevo diseño de la app a la web
1. Escribe el HTML actual del artifact en `index.html` tal cual.
2. Vuelve a poner el bloque `<!-- WEB --> … <!-- /WEB -->` justo después de `<title>`.
3. Si la página lee una colección nueva, no hay que tocar nada más: `am-shim.js` sirve cualquier colección.
4. Commit y push a `main`.
